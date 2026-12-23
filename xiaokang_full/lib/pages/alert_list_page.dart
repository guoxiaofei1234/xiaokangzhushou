import 'package:flutter/material.dart';
import 'package:cached_network_image/cached_network_image.dart';
import '../services/http_service.dart';
import '../models/alert_model.dart';

class AlertListPage extends StatefulWidget {
  const AlertListPage({super.key});
  @override
  State<AlertListPage> createState() => _AlertListPageState();
}

class _AlertListPageState extends State<AlertListPage> {
  List<AlertModel> _list = [];
  bool _loading = true;

  Future<void> _load() async {
    setState(() => _loading = true);
    try {
      final data = await HttpService.get('/api/alert/list', query: {'limit': 100});
      _list = (data as List).map((e) => AlertModel.fromJson(e)).toList();
    } catch (e) { debugPrint('$e'); }
    setState(() => _loading = false);
  }

  @override
  void initState() { super.initState(); _load(); }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('告警消息'),
        backgroundColor: Colors.indigo,
        actions: [IconButton(onPressed: _load, icon: const Icon(Icons.refresh))],
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _list.isEmpty
              ? const Center(child: Text('暂无告警'))
              : ListView.builder(
                  itemCount: _list.length,
                  itemBuilder: (_, i) {
                    final a = _list[i];
                    return Card(
                      margin: const EdgeInsets.symmetric(
                          horizontal: 12, vertical: 6),
                      child: ListTile(
                        leading: const CircleAvatar(
                          backgroundColor: Colors.redAccent,
                          child: Icon(Icons.warning, color: Colors.white),
                        ),
                        title: Text(a.msg),
                        subtitle: Text(
                          '${a.deviceId}\n${a.alertTime}',
                          style: const TextStyle(fontSize: 12),
                        ),
                        isThreeLine: true,
                        trailing: a.picUrl.isEmpty
                            ? null
                            : ClipRRect(
                                borderRadius: BorderRadius.circular(6),
                                child: CachedNetworkImage(
                                  imageUrl: '$kBaseUrl${a.picUrl}',
                                  width: 60, height: 45, fit: BoxFit.cover,
                                ),
                              ),
                      ),
                    );
                  }),
    );
  }
}