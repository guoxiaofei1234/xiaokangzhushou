# -*- coding: utf-8 -*-
"""
小康助手 · Flask 后端
------------------------------------------------
功能定位：
 1. 用户注册/登录（网页 + Flutter APP 共用同一账号体系）
 2. 用户自动生成 UID（用户唯一 ID）与 SPT（推送令牌，对标 WxPusher）
 3. 用户 <-> 设备 多对多绑定
 4. 树莓派上报传感器原始数据（不判定，只存储）
 5. 树莓派上报告警（本地判定后），后端查询绑定用户并推送
 6. 拍照任务下发 / 树莓派轮询 / 图片上传
 7. 历史数据、告警、图片查询
重要规则：告警逻辑全部在树莓派本地，后端不做任何阈值判断。
"""
import os
import uuid
import sqlite3
import logging
from datetime import datetime
from functools import wraps
from flask import Flask, request, jsonify, g, send_from_directory
from flask_cors import CORS
# ==================== 路径配置 ====================
BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, 'instance')         # SQLite 数据库目录
STATIC_DIR   = os.path.join(BASE_DIR, 'static')           # 静态资源根
PHOTO_DIR    = os.path.join(STATIC_DIR, 'photos')         # 图片存放
DB_PATH      = os.path.join(INSTANCE_DIR, 'site.db')
os.makedirs(INSTANCE_DIR, exist_ok=True)
os.makedirs(PHOTO_DIR,    exist_ok=True)
# ==================== Flask 初始化 ====================
app = Flask(__name__, static_folder=STATIC_DIR, static_url_path='/static')
app.config['MAX_CONTENT_LENGTH'] = 32 * 1024 * 1024       # 上传图片最大 32MB
CORS(app, resources={r"/api/*": {"origins": "*"}})        # 允许跨域
logging.basicConfig(level=logging.INFO,
                    format='[%(asctime)s] %(levelname)s %(message)s')
# ==================== 数据库工具 ====================
def get_db():
    """获取数据库连接（每个请求独立）"""
    if 'db' not in g:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        g.db = conn
    return g.db
@app.teardown_appcontext
def close_db(exc):
    db = g.pop('db', None)
    if db is not None:
        db.close()
def query_one(sql, args=()):
    cur = get_db().execute(sql, args)
    row = cur.fetchone()
    cur.close()
    return dict(row) if row else None
def query_all(sql, args=()):
    cur = get_db().execute(sql, args)
    rows = cur.fetchall()
    cur.close()
    return [dict(r) for r in rows]
def execute(sql, args=()):
    db = get_db()
    cur = db.execute(sql, args)
    db.commit()
    lastid = cur.lastrowid
    cur.close()
    return lastid
def now_str():
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
# ==================== 数据库初始化 ====================
def init_db():
    """建表（如果不存在），首次运行自动执行"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # 用户表
    c.execute("""
    CREATE TABLE IF NOT EXISTS user (
        uid          TEXT PRIMARY KEY,    -- 用户唯一 ID（uuid）
        phone        TEXT UNIQUE,         -- 手机号，登录凭证
        spt          TEXT UNIQUE,         -- 推送令牌 SPT（对标 WxPusher）
        login_token  TEXT,                -- 最近一次登录 token
        create_time  TEXT
    )""")
    # 设备表
    c.execute("""
    CREATE TABLE IF NOT EXISTS device (
        device_id     TEXT PRIMARY KEY,   -- 树莓派设备唯一 ID
        device_name   TEXT,               -- 用户可自定义名称
        device_secret TEXT,               -- 上报鉴权密钥
        create_time   TEXT
    )""")
    # 用户-设备关联表（多对多）
    c.execute("""
    CREATE TABLE IF NOT EXISTS user_device_rel (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        uid       TEXT,
        device_id TEXT,
        UNIQUE(uid, device_id)
    )""")
    # 传感器数据表
    c.execute("""
    CREATE TABLE IF NOT EXISTS sensor_data (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        device_id   TEXT,
        temperature REAL,
        light       REAL,
        heart_rate  INTEGER,
        fire        INTEGER,   -- 0=正常 1=火警
        fall        INTEGER,   -- 0=正常 1=跌倒
        report_time TEXT
    )""")
    # 告警记录表
    c.execute("""
    CREATE TABLE IF NOT EXISTS alert_record (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        device_id  TEXT,
        msg        TEXT,
        pic_url    TEXT,
        alert_time TEXT
    )""")
    # 拍照任务表
    c.execute("""
    CREATE TABLE IF NOT EXISTS photo_task (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        device_id   TEXT,
        task_status INTEGER DEFAULT 0,   -- 0待执行 1已完成 2失败
        create_time TEXT,
        finish_time TEXT,
        pic_url     TEXT
    )""")
    # 索引优化
    c.execute("CREATE INDEX IF NOT EXISTS idx_sensor_dev ON sensor_data(device_id, id)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_alert_dev  ON alert_record(device_id, id)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_task_dev   ON photo_task(device_id, task_status)")
    conn.commit()
    conn.close()
    logging.info("数据库初始化完成：%s", DB_PATH)

# ========== 全局执行初始化，python app.py / gunicorn 都能触发建表 ==========
init_db()

# ==================== 通用响应 ====================
def ok(data=None, msg='ok'):
    return jsonify({'code': 0, 'msg': msg, 'data': data})
def fail(msg='error', code=400):
    return jsonify({'code': code, 'msg': msg, 'data': None}), 200
# ==================== 鉴权装饰器 ====================
def token_required(f):
    """用户侧接口：Header 携带 Authorization: Bearer {login_token}"""
    @wraps(f)
    def wrapper(*args, **kwargs):
        auth = request.headers.get('Authorization', '')
        token = auth.replace('Bearer ', '').strip()
        if not token:
            return fail('缺少登录 token', 401)
        user = query_one("SELECT * FROM user WHERE login_token=?", (token,))
        if not user:
            return fail('token 无效或已过期', 401)
        g.user = user
        return f(*args, **kwargs)
    return wrapper
def device_required(f):
    """树莓派上报接口：Header 携带 X-Device-Secret: {device_secret}"""
    @wraps(f)
    def wrapper(*args, **kwargs):
        secret = request.headers.get('X-Device-Secret', '').strip()
        if not secret:
            return fail('缺少设备密钥', 401)
        device = query_one("SELECT * FROM device WHERE device_secret=?", (secret,))
        if not device:
            return fail('设备密钥无效', 401)
        g.device = device
        return f(*args, **kwargs)
    return wrapper
# ==================== 模拟推送（对标 WxPusher） ====================
def push_to_user(uid, spt, title, content):
    """
    推送消息给指定用户。
    生产环境可对接：WxPusher / 极光推送 / 个推 / 自研长连接。
    这里打印日志，方便调试。
    """
    logging.info(f"[推送] UID={uid} SPT={spt} | {title} | {content}")
    # 例：requests.post('https://wxpusher.zjiecode.com/api/send/message', json={...})
    return True
# ==================================================================
#                     用户账号接口
# ==================================================================
@app.route('/api/user/register', methods=['POST'])
def user_register():
    """
    用户注册
    Body: { "phone": "13800001111" }
    返回: { uid, spt, phone }
    """
    data  = request.get_json(silent=True) or {}
    phone = (data.get('phone') or '').strip()
    if not phone or len(phone) < 6:
        return fail('手机号不合法')
    exist = query_one("SELECT uid FROM user WHERE phone=?", (phone,))
    if exist:
        return fail('该手机号已注册', 409)
    uid = str(uuid.uuid4())                     # 用户唯一 ID
    spt = 'SPT_' + uuid.uuid4().hex             # 推送令牌（对标 WxPusher）
    execute(
        "INSERT INTO user(uid, phone, spt, login_token, create_time) VALUES(?,?,?,?,?)",
        (uid, phone, spt, '', now_str())
    )
    logging.info(f"[注册] 新用户 {phone} uid={uid}")
    return ok({'uid': uid, 'spt': spt, 'phone': phone})
@app.route('/api/user/login', methods=['POST'])
def user_login():
    """
    用户登录（网页 + APP 共用）
    Body: { "phone": "13800001111" }
    返回: { uid, spt, token }
    """
    data  = request.get_json(silent=True) or {}
    phone = (data.get('phone') or '').strip()
    user = query_one("SELECT * FROM user WHERE phone=?", (phone,))
    if not user:
        return fail('用户不存在，请先注册', 404)
    token = uuid.uuid4().hex
    execute("UPDATE user SET login_token=? WHERE uid=?", (token, user['uid']))
    return ok({'uid': user['uid'], 'spt': user['spt'],
               'phone': user['phone'], 'token': token})
@app.route('/api/user/info', methods=['GET'])
@token_required
def user_info():
    """获取当前登录用户信息"""
    u = g.user
    return ok({'uid': u['uid'], 'spt': u['spt'], 'phone': u['phone'],
               'create_time': u['create_time']})
# ==================================================================
#                     设备管理接口
# ==================================================================
@app.route('/api/device/register', methods=['POST'])
def device_register():
    """
    树莓派设备注册（首次上电调用一次即可，device_id/secret 建议持久化）
    Body: { "device_name": "客厅树莓派" }
    返回: { device_id, device_secret }
    """
    data = request.get_json(silent=True) or {}
    name = (data.get('device_name') or '未命名设备').strip()
    device_id     = 'DEV_' + uuid.uuid4().hex[:16]
    device_secret = uuid.uuid4().hex
    execute(
        "INSERT INTO device(device_id, device_name, device_secret, create_time) VALUES(?,?,?,?)",
        (device_id, name, device_secret, now_str())
    )
    logging.info(f"[设备注册] {device_id} / {name}")
    return ok({'device_id': device_id, 'device_secret': device_secret,
               'device_name': name})
@app.route('/api/user/bind-device', methods=['POST'])
@token_required
def bind_device():
    """
    绑定设备（多对多）
    Body: { "device_id": "DEV_xxx" }
    """
    data = request.get_json(silent=True) or {}
    device_id = (data.get('device_id') or '').strip()
    uid = g.user['uid']
    dev = query_one("SELECT * FROM device WHERE device_id=?", (device_id,))
    if not dev:
        return fail('设备不存在', 404)
    exist = query_one(
        "SELECT id FROM user_device_rel WHERE uid=? AND device_id=?",
        (uid, device_id))
    if exist:
        return fail('已绑定该设备')
    execute("INSERT INTO user_device_rel(uid, device_id) VALUES(?,?)",
            (uid, device_id))
    return ok(msg='绑定成功')
@app.route('/api/user/unbind-device', methods=['POST'])
@token_required
def unbind_device():
    """解绑设备 Body: { "device_id": "DEV_xxx" }"""
    data = request.get_json(silent=True) or {}
    device_id = (data.get('device_id') or '').strip()
    uid = g.user['uid']
    execute("DELETE FROM user_device_rel WHERE uid=? AND device_id=?",
            (uid, device_id))
    return ok(msg='解绑成功')
@app.route('/api/user/devices', methods=['GET'])
@token_required
def user_devices():
    """获取当前用户绑定的全部设备，附带最新一条传感器数据"""
    uid = g.user['uid']
    rows = query_all("""
        SELECT d.device_id, d.device_name, d.create_time
        FROM user_device_rel r
        JOIN device d ON r.device_id = d.device_id
        WHERE r.uid = ?
        ORDER BY d.create_time DESC
    """, (uid,))
    for d in rows:
        latest = query_one(
            "SELECT * FROM sensor_data WHERE device_id=? ORDER BY id DESC LIMIT 1",
            (d['device_id'],))
        d['latest'] = latest
    return ok(rows)
@app.route('/api/device/detail', methods=['GET'])
@token_required
def device_detail():
    """获取单台设备基础信息"""
    device_id = request.args.get('device_id', '').strip()
    dev = query_one("SELECT device_id, device_name, create_time FROM device WHERE device_id=?",
                    (device_id,))
    if not dev:
        return fail('设备不存在', 404)
    return ok(dev)
# ==================================================================
#                    树莓派上报接口（硬件端）
# ==================================================================
@app.route('/api/device/upload-sensor', methods=['POST'])
@device_required
def upload_sensor():
    """
    树莓派上报实时传感器数据
    Header: X-Device-Secret
    Body:
      {
        "temperature": 26.5,
        "light": 312.0,
        "heart_rate": 78,
        "fire": 0,
        "fall": 0
      }
    注意：后端不做任何告警判断，只负责写入。
    """
    d = request.get_json(silent=True) or {}
    device_id = g.device['device_id']
    execute("""
        INSERT INTO sensor_data
            (device_id, temperature, light, heart_rate, fire, fall, report_time)
        VALUES (?,?,?,?,?,?,?)
    """, (
        device_id,
        float(d.get('temperature') or 0),
        float(d.get('light') or 0),
        int(d.get('heart_rate') or 0),
        int(d.get('fire') or 0),
        int(d.get('fall') or 0),
        now_str(),
    ))
    return ok(msg='上传成功')
@app.route('/api/device/upload-alert', methods=['POST'])
@device_required
def upload_alert():
    """
    树莓派上报告警（树莓派本地判定后调用）
    Header: X-Device-Secret
    Body: { "msg": "检测到跌倒", "pic_url": "/static/photos/xxx.jpg" }
    后端行为：
      1. 写入 alert_record
      2. 查询所有绑定该设备的用户 UID，逐个推送
    """
    d = request.get_json(silent=True) or {}
    device_id = g.device['device_id']
    msg     = (d.get('msg') or '未知告警').strip()
    pic_url = d.get('pic_url') or ''
    execute("INSERT INTO alert_record(device_id, msg, pic_url, alert_time) VALUES(?,?,?,?)",
            (device_id, msg, pic_url, now_str()))
    # 查询所有绑定此设备的用户
    users = query_all("""
        SELECT u.uid, u.spt FROM user_device_rel r
        JOIN user u ON r.uid = u.uid
        WHERE r.device_id = ?
    """, (device_id,))
    for u in users:
        push_to_user(u['uid'], u['spt'], f'告警 · {device_id}', msg)
    return ok({'pushed': len(users)}, msg='告警已接收并推送')
@app.route('/api/device/poll-photo-task', methods=['GET'])
@device_required
def poll_photo_task():
    """
    树莓派轮询拍照任务
    Header: X-Device-Secret
    Query : device_id=DEV_xxx （可选，默认取密钥对应设备）
    返回: { "task": { "id": 1 } } 或 { "task": null }
    """
    device_id = request.args.get('device_id') or g.device['device_id']
    task = query_one("""
        SELECT id, create_time FROM photo_task
        WHERE device_id=? AND task_status=0
        ORDER BY id ASC LIMIT 1
    """, (device_id,))
    return ok({'task': task})
@app.route('/api/device/upload-photo', methods=['POST'])
@device_required
def upload_photo():
    """
    树莓派上传拍照图片
    Header: X-Device-Secret
    Form-Data:
      file    : 图片文件
      task_id : (可选) 关联拍照任务 id
    返回: { pic_url }
    """
    if 'file' not in request.files:
        return fail('缺少 file 字段')
    f = request.files['file']
    task_id = request.form.get('task_id')
    ext = os.path.splitext(f.filename or '')[1] or '.jpg'
    filename = f"{g.device['device_id']}_{int(datetime.now().timestamp()*1000)}{ext}"
    save_path = os.path.join(PHOTO_DIR, filename)
    f.save(save_path)
    pic_url = f"/static/photos/{filename}"
    # 如果携带了 task_id，则标记该任务已完成
    if task_id:
        execute("""
            UPDATE photo_task
            SET task_status=1, finish_time=?, pic_url=?
            WHERE id=?
        """, (now_str(), pic_url, task_id))
    logging.info(f"[图片上传] {pic_url}")
    return ok({'pic_url': pic_url})
# ==================================================================
#                     拍照任务接口（APP / 网页调用）
# ==================================================================
@app.route('/api/photo/create-task', methods=['POST'])
@token_required
def create_photo_task():
    """
    用户下发拍照指令
    Body: { "device_id": "DEV_xxx" }
    返回: { "task_id": 12 }
    """
    data = request.get_json(silent=True) or {}
    device_id = (data.get('device_id') or '').strip()
    dev = query_one("SELECT device_id FROM device WHERE device_id=?", (device_id,))
    if not dev:
        return fail('设备不存在', 404)
    # 校验当前用户是否绑定了该设备
    rel = query_one("SELECT id FROM user_device_rel WHERE uid=? AND device_id=?",
                    (g.user['uid'], device_id))
    if not rel:
        return fail('未绑定该设备', 403)
    task_id = execute("""
        INSERT INTO photo_task(device_id, task_status, create_time)
        VALUES(?,0,?)
    """, (device_id, now_str()))
    return ok({'task_id': task_id}, msg='任务已下发')
# ==================================================================
#                       数据查询接口
# ==================================================================
@app.route('/api/sensor/latest', methods=['GET'])
@token_required
def sensor_latest():
    """获取设备最新一条传感器数据  ?device_id=DEV_xxx"""
    device_id = request.args.get('device_id', '').strip()
    row = query_one(
        "SELECT * FROM sensor_data WHERE device_id=? ORDER BY id DESC LIMIT 1",
        (device_id,))
    return ok(row)
@app.route('/api/sensor/history', methods=['GET'])
@token_required
def sensor_history():
    """获取传感器历史数据（ECharts 绘图）
       ?device_id=DEV_xxx&limit=100
    """
    device_id = request.args.get('device_id', '').strip()
    limit = int(request.args.get('limit', 100))
    rows = query_all("""
        SELECT * FROM sensor_data WHERE device_id=?
        ORDER BY id DESC LIMIT ?
    """, (device_id, limit))
    rows.reverse()   # 按时间正序返回
    return ok(rows)
@app.route('/api/alert/list', methods=['GET'])
@token_required
def alert_list():
    """告警历史  ?device_id=DEV_xxx&limit=50 （device_id 可省略=查全部）"""
    device_id = request.args.get('device_id', '').strip()
    limit = int(request.args.get('limit', 50))
    if device_id:
        rows = query_all("""
            SELECT a.*, d.device_name FROM alert_record a
            LEFT JOIN device d ON a.device_id = d.device_id
            WHERE a.device_id = ?
            ORDER BY a.id DESC LIMIT ?
        """, (device_id, limit))
    else:
        rows = query_all("""
            SELECT a.*, d.device_name FROM alert_record a
            LEFT JOIN device d ON a.device_id = d.device_id
            WHERE a.device_id IN (
                SELECT device_id FROM user_device_rel WHERE uid=?
            )
            ORDER BY a.id DESC LIMIT ?
        """, (g.user['uid'], limit))
    return ok(rows)
@app.route('/api/photo/list', methods=['GET'])
@token_required
def photo_list():
    """查询设备历史拍照图片  ?device_id=DEV_xxx"""
    device_id = request.args.get('device_id', '').strip()
    rows = query_all("""
        SELECT id, device_id, pic_url, finish_time FROM photo_task
        WHERE device_id=? AND task_status=1 AND pic_url IS NOT NULL
        ORDER BY id DESC LIMIT 100
    """, (device_id,))
    return ok(rows)
# ==================================================================
#                       健康检查
# ==================================================================
@app.route('/', methods=['GET'])
def index():
    return jsonify({'code': 0, 'msg': '小康助手后端已启动', 'time': now_str()})
# ==================================================================
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=False)
