import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../services/http_service.dart';

class UserProvider extends ChangeNotifier {
  String uid = '';
  String spt = '';
  String phone = '';
  String token = '';

  Future<void> loadFromLocal() async {
    final sp = await SharedPreferences.getInstance();
    uid   = sp.getString('uid')   ?? '';
    spt   = sp.getString('spt')   ?? '';
    phone = sp.getString('phone') ?? '';
    token = sp.getString('token') ?? '';
    HttpService.dio.options.headers['Authorization'] = 'Bearer $token';
    notifyListeners();
  }

  Future<void> login(String phoneInput) async {
    dynamic data;
    try {
      data = await HttpService.post('/api/user/login', {'phone': phoneInput});
    } catch (_) {
      await HttpService.post('/api/user/register', {'phone': phoneInput});
      data = await HttpService.post('/api/user/login', {'phone': phoneInput});
    }
    uid   = data['uid'];
    spt   = data['spt'];
    phone = data['phone'];
    token = data['token'];

    HttpService.dio.options.headers['Authorization'] = 'Bearer $token';

    final sp = await SharedPreferences.getInstance();
    await sp.setString('uid',   uid);
    await sp.setString('spt',   spt);
    await sp.setString('phone', phone);
    await sp.setString('token', token);
    notifyListeners();
  }

  Future<void> logout() async {
    uid = spt = phone = token = '';
    final sp = await SharedPreferences.getInstance();
    await sp.clear();
    HttpService.dio.options.headers['Authorization'] = '';
    notifyListeners();
  }
}