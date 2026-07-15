import 'package:shared_preferences/shared_preferences.dart';

class Session {
  static Future<SharedPreferences> get _prefs async =>
      await SharedPreferences.getInstance();

  static Future<void> saveUser({
    required int userId,
    required String username,
    required String namaLengkap,
    required String email,
    required String role,
  }) async {
    final prefs = await _prefs;

    await prefs.setInt("user_id", userId);
    await prefs.setString("username", username);
    await prefs.setString("nama_lengkap", namaLengkap);
    await prefs.setString("email", email);
    await prefs.setString("role", role);
    await prefs.setBool("is_login", true);
  }

  static Future<int?> getUserId() async {
    final prefs = await _prefs;
    return prefs.getInt("user_id");
  }

  static Future<String> getUsername() async {
    final prefs = await _prefs;
    return prefs.getString("username") ?? "";
  }

  static Future<String> getNama() async {
    final prefs = await _prefs;
    return prefs.getString("nama_lengkap") ?? "";
  }

  static Future<String> getEmail() async {
    final prefs = await _prefs;
    return prefs.getString("email") ?? "";
  }

  static Future<String> getRole() async {
    final prefs = await _prefs;
    return prefs.getString("role") ?? "Petani";
  }

  static Future<bool> isLogin() async {
    final prefs = await _prefs;
    return prefs.getBool("is_login") ?? false;
  }

  static Future<void> logout() async {
    final prefs = await _prefs;
    await prefs.clear();
  }
}
