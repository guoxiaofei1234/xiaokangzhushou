import 'package:flutter/material.dart';
import 'package:cached_network_image/cached_network_image.dart';
import '../models/device_model.dart';
import '../services/http_service.dart';

class DeviceDetailPage extends StatefulWidget {
  final DeviceModel device;
  const DeviceDetailPage({super.key, required this.device});

  @override
  State<DeviceDetailPage> createState() => _DeviceDetailPageState();
}

class _DeviceDetailPageState extends State<DeviceDetailPage> {
  Map<String, dynamic>? _latest;
  List<dynamic> _photos = [];
  bool _shooting = false;

  Future<void> _loadLatest() async {
    try {
      final d = await HttpService.get('/api/sensor/latest',
          query: {'device_id': widget.device.deviceId});
      setState(() => _latest = d);
    } catch (e) { debugPrint('$e'); }
  }

  Future<void> _loadPhotos() async {
    try {
      final p = await HttpService.get('/api/photo/list',
          query: {'device_id': widget.device.deviceId});
      setState(() => _photos = p);
    } catch (e) { debugPrint('$e'); }
  }

  Future<void> _takePhoto() async {
    setState(() => _shooting = true);
    try {
      await HttpService.post('/api/photo/create-task',
          {'device_id': widget.device.deviceId});
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('拍照指令已下发，请稍候刷新查看')));
      }
      // 等待树莓派执行（8 秒后刷新图片列表）
      await Future.delayed(const Duration(seconds: 8));
      await _loadPhotos();
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text('$e')));
      }
    }
    setState(() => _shooting = false);
  }

  @override
  void initState() {
    super.initState();
    _loadLatest(); _loadPhotos();
    // 定时刷新传感器数据
    Future.doWhile(() async {
      await Future.delayed(const Duration(seconds: 5));
      if (!mounted) return false;
      await _loadLatest();
      return true;
    });
  }

  Widget _metricCard(String title, String value, Color color, IconData icon) {
    return Container(
      width: 110, padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: color.withOpacity(0.1),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: color.withOpacity(0.3)),
      ),
      child: Column(children: [
        Icon(icon, color: color),
        const SizedBox(height: 6),
        Text(value, style: TextStyle(
            color: color, fontSize: 18, fontWeight: FontWeight.bold)),
        Text(title, style: const TextStyle(fontSize: 12, color: Colors.grey)),
      ]),
    );
  }

  @override
  Widget build(BuildContext context) {
    final d = _latest ?? {};
    return Scaffold(
      appBar: AppBar(
        title: Text(widget.device.deviceName),
        backgroundColor: Colors.indigo,
      ),
      body: ListView(
        padding: const EdgeInsets.all(14),
        children: [
          const Text('实时数据',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
          const SizedBox(height: 10),
          Wrap(
            spacing: 10, runSpacing: 10,
            children: [
              _metricCard('温度', '${d['temperature'] ?? '--'}°C',
                  Colors.redAccent, Icons.thermostat),
              _metricCard('光照', '${d['light'] ?? '--'}',
                  Colors.orange, Icons.wb_sunny),
              _metricCard('心跳', '${d['heart_rate'] ?? '--'}',
                  Colors.green, Icons.favorite),
              _metricCard('火灾', (d['fire'] == 1) ? '火警' : '正常',
                  (d['fire'] == 1) ? Colors.deepOrange : Colors.grey,
                  Icons.local_fire_department),
              _metricCard('摔倒', (d['fall'] == 1) ? '跌倒' : '正常',
                  (d['fall'] == 1) ? Colors.purple : Colors.grey,
                  Icons.accessibility_new),
            ],
          ),
          const SizedBox(height: 24),
          SizedBox(
            height: 48,
            child: ElevatedButton.icon(
              onPressed: _shooting ? null : _takePhoto,
              icon: const Icon(Icons.camera_alt),
              label: Text(_shooting ? '下发中...' : '下发拍照指令'),
              style: ElevatedButton.styleFrom(
                backgroundColor: Colors.indigo,
                shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(10))),
            ),
          ),
          const SizedBox(height: 24),
          const Text('历史图片',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
          const SizedBox(height: 10),
          GridView.count(
            shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(),
            crossAxisCount: 3, mainAxisSpacing: 8, crossAxisSpacing: 8,
            children: _photos.map((p) {
              final url = '$kBaseUrl${p['pic_url']}';
              return ClipRRect(
                borderRadius: BorderRadius.circular(8),
                child: CachedNetworkImage(
                  imageUrl: url, fit: BoxFit.cover,
                  placeholder: (_, __) => const Center(
                      child: CircularProgressIndicator(strokeWidth: 2)),
                  errorWidget: (_, __, ___) => const Icon(Icons.broken_image),
                ),
              );
            }).toList(),
          ),
        ],
      ),
    );
  }
}