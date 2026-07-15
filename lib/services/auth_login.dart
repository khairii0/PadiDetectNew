import 'dart:convert';
import 'package:http/http.dart' as http;

import '../utils/api.dart';

class LoginService {
  static Future<Map<String, dynamic>> login({
    required String username,
    required String password,
  }) async {
    final response = await http.post(
      Uri.parse("${Api.baseUrl}/mobile/login"),
      headers: {
        "Content-Type": "application/json",
      },
      body: jsonEncode({
        "username": username,
        "password": password,
      }),
    );

    print("STATUS : ${response.statusCode}");
    print("BODY : ${response.body}");

    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    } else {
      throw Exception(response.body);
    }
  }
}
