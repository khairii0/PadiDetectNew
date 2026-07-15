import 'dart:convert';
import 'package:http/http.dart' as http;

import '../utils/api.dart';

class AuthService {
  static const String baseUrl = Api.baseUrl;

  static Future<Map<String, dynamic>> register({
    required String namaLengkap,
    required String username,
    required String email,
    required String password,
    required String nomorTelepon,
    required String alamat,
  }) async {
    final response = await http.post(
      Uri.parse("$baseUrl/mobile/register"),
      headers: {
        "Content-Type": "application/json",
      },
      body: jsonEncode({
        "nama_lengkap": namaLengkap,
        "username": username,
        "email": email,
        "password": password,
        "nomor_telepon": nomorTelepon,
        "alamat": alamat,
      }),
    );

    return jsonDecode(response.body);
  }
}
