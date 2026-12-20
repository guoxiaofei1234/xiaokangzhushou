class AlertModel {
  final int id;
  final String deviceId;
  final String deviceName;
  final String msg;
  final String picUrl;
  final String alertTime;

  AlertModel({
    required this.id,
    required this.deviceId,
    required this.deviceName,
    required this.msg,
    required this.picUrl,
    required this.alertTime,
  });

  factory AlertModel.fromJson(Map<String, dynamic> j) => AlertModel(
        id:         j['id']          ?? 0,
        deviceId:   j['device_id']   ?? '',
        deviceName: j['device_name'] ?? '',
        msg:        j['msg']         ?? '',
        picUrl:     j['pic_url']     ?? '',
        alertTime:  j['alert_time']  ?? '',
      );
}