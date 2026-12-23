class DeviceModel {
  final String deviceId;
  final String deviceName;
  final Map<String, dynamic>? latest;

  DeviceModel({
    required this.deviceId,
    required this.deviceName,
    this.latest,
  });

  factory DeviceModel.fromJson(Map<String, dynamic> j) => DeviceModel(
        deviceId:   j['device_id']   ?? '',
        deviceName: j['device_name'] ?? '未命名设备',
        latest:     j['latest'],
      );
}