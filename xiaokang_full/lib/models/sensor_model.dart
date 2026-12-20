class SensorModel {
  final double temperature;
  final double light;
  final int heartRate;
  final int fire;
  final int fall;
  final String reportTime;

  SensorModel({
    required this.temperature,
    required this.light,
    required this.heartRate,
    required this.fire,
    required this.fall,
    required this.reportTime,
  });

  factory SensorModel.fromJson(Map<String, dynamic> j) => SensorModel(
        temperature: (j['temperature'] ?? 0).toDouble(),
        light:       (j['light']       ?? 0).toDouble(),
        heartRate:   (j['heart_rate']  ?? 0).toInt(),
        fire:        (j['fire']        ?? 0).toInt(),
        fall:        (j['fall']        ?? 0).toInt(),
        reportTime:  j['report_time']  ?? '',
      );
}