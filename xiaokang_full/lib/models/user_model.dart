class UserModel {
  final String uid;
  final String spt;
  final String phone;
  final String token;

  UserModel({
    required this.uid,
    required this.spt,
    required this.phone,
    required this.token,
  });

  factory UserModel.fromJson(Map<String, dynamic> j) => UserModel(
        uid:   j['uid']   ?? '',
        spt:   j['spt']   ?? '',
        phone: j['phone'] ?? '',
        token: j['token'] ?? '',
      );
}