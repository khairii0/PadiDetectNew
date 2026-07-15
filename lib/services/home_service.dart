import 'dart:convert';
import 'package:http/http.dart' as http;

import '../utils/api.dart';

class HomeService {
  static Future<Map<String, dynamic>> getHome(int userId) async {
    final response = await http.get(
      Uri.parse("${Api.baseUrl}/mobile/home/$userId"),
    );

    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    }

    throw Exception("Gagal mengambil data Home");
  }
}
