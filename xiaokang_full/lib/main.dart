import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import 'providers/user_provider.dart';
import 'pages/login_page.dart';
import 'pages/device_list_page.dart';
import 'pages/alert_list_page.dart';
import 'pages/mine_page.dart';

void main() {
  runApp(
    ChangeNotifierProvider(
      create: (_) => UserProvider()..loadFromLocal(),
      child: const XiaoKangApp(),
    ),
  );
}

class XiaoKangApp extends StatelessWidget {
  const XiaoKangApp({super.key});
  @override
  Widget build(BuildContext context) {
    final user = context.watch<UserProvider>();
    return MaterialApp(
      title: '小康助手',
      theme: ThemeData(
        primarySwatch: Colors.indigo,
        scaffoldBackgroundColor: const Color(0xFFF5F7FB),
      ),
      home: user.token.isEmpty ? const LoginPage() : const MainTabs(),
      debugShowCheckedModeBanner: false,
    );
  }
}

class MainTabs extends StatefulWidget {
  const MainTabs({super.key});
  @override
  State<MainTabs> createState() => _MainTabsState();
}

class _MainTabsState extends State<MainTabs> {
  int _index = 0;
  static const _pages = [DeviceListPage(), AlertListPage(), MinePage()];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: _pages[_index],
      bottomNavigationBar: BottomNavigationBar(
        currentIndex: _index,
        selectedItemColor: Colors.indigo,
        onTap: (i) => setState(() => _index = i),
        items: const [
          BottomNavigationBarItem(icon: Icon(Icons.devices), label: '设备'),
          BottomNavigationBarItem(icon: Icon(Icons.notifications), label: '消息'),
          BottomNavigationBarItem(icon: Icon(Icons.person), label: '我的'),
        ],
      ),
    );
  }
}
