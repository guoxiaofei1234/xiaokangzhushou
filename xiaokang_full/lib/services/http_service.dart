import 'package:dio/dio.dart';

// ⚠️ 改成你的腾讯云公网 IP + 端口，必须加 http://
const String kBaseUrl = 'http://49.232.28.99:5001';

class HttpService {
  static final Dio dio = Dio(
    BaseOptions(
      baseUrl: kBaseUrl,
      connectTimeout: const Duration(seconds: 10),
      receiveTimeout: const Duration(seconds: 10),
    ),
  );
  static Future<dynamic> _handle(Response res) async {
    final body = res.data;
    if (body is Map && body['code'] == 0) return body['data'];
    throw Exception(body is Map ? body['msg'] : '请求失败');
  }

  static Future<dynamic> post(String path, Map data) async {
    final res = await dio.post(path, data: data.cast<String, dynamic>());
    return _handle(res);
  }

  static Future<dynamic> get(String path, {Map? query}) async {
    final res = await dio.get(
      path,
      queryParameters: query?.cast<String, dynamic>(),
    );
    return _handle(res);
  }
}
