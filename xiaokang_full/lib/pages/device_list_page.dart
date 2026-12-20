import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../services/http_service.dart';
import '../models/device_model.dart';
import '../providers/user_provider.dart';
import 'device_detail_page.dart';

class DeviceListPage extends StatefulWidget {
  const DeviceListPage({super.key});
  @override
  State<DeviceListPage> createState() => _DeviceListPageState();
}

class _DeviceListPageState extends State<DeviceListPage> {
  List<DeviceModel> _devices = [];
  bool _loading = true;

  Future<void> _load() async {
    setState(() => _loading = true);
    try {
      final data = await HttpService.get('/api/user/devices');
      _devices = (data as List)
          .map((e) => DeviceModel.fromJson(e))
          .toList();
    } catch (e) {
      debugPrint('加载设备失败 $e');
    }
    setState(() => _loading = false);
  }

  Future<void> _bindDialog() async {
    final ctrl = TextEditingController();
    await showDialog(context: context, builder: (ctx) => AlertDialog(
      title: const Text('绑定设备'),
      content: TextField(
        controller: ctrl,
        decoration: const InputDecoration(hintText: '输入设备 ID，例如 DEV_xxxx'),
      ),
      actions: [
        TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('取消')),
        ElevatedButton(onPressed: () async {
          try {
            await HttpService.post('/api/user/bind-device',
                {'device_id': ctrl.text.trim()});
            if (ctx.mounted) Navigator.pop(ctx);
            _load();
          } catch (e) {
            if (ctx.mounted) {
              ScaffoldMessenger.of(ctx).showSnackBar(
                  SnackBar(content: Text('$e')));
            }
          }
        }, child: const Text('绑定')),
      ],
    ));
  }

  @override
  void initState() { super.initState(); _load(); }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('我的设备'),
        backgroundColor: Colors.indigo,
        actions: [
          IconButton(onPressed: _bindDialog, icon: const Icon(Icons.add)),
          IconButton(onPressed: _load, icon: const Icon(Icons.refresh)),
        ],
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : RefreshIndicator(
              onRefresh: _load,
              child: _devices.isEmpty
                  ? const Center(child: Text('暂无设备，点右上角 + 绑定'))
                  : ListView.builder(
                      itemCount: _devices.length,
                      itemBuilder: (_, i) {
                        final d = _devices[i];
                        return Card(
                          margin: const EdgeInsets.symmetric(
                              horizontal: 12, vertical: 6),
                          child: ListTile(
                            leading: const CircleAvatar(
                              backgroundColor: Colors.indigo,
                              child: Icon(Icons.router, color: Colors.white),
                            ),
                            title: Text(d.deviceName),
                            subtitle: Text(d.deviceId,
                                style: const TextStyle(fontSize: 12)),
                            trailing: const Icon(Icons.chevron_right),
                            onTap: () async {
                              await Navigator.push(context,
                                MaterialPageRoute(builder: (_) =>
                                    DeviceDetailPage(device: d)));
                              _load();
                            },
                          ),
                        );
                      })),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: () async {
          await context.read<UserProvider>().logout();
        },
        icon: const Icon(Icons.logout),
        label: const Text('退出'),
        backgroundColor: Colors.redAccent,
      ),
    );
  }
}