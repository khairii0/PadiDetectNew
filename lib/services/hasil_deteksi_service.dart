import 'dart:convert';
import 'package:http/http.dart' as http;

import '../utils/api.dart';

class HasilDeteksiService {
  /// Mengambil detail hasil deteksi berdasarkan ID deteksi
  static Future<Map<String, dynamic>> getDetail(int deteksiId) async {
    final response = await http.get(
      Uri.parse(
        "${Api.baseUrl}/mobile/history/detail/$deteksiId",
      ),
    );

    print("STATUS : ${response.statusCode}");
    print("BODY : ${response.body}");

    if (response.statusCode == 200) {
      final json = jsonDecode(response.body);

      if (json["success"] == true) {
        return json["data"];
      } else {
        throw Exception(
          json["message"] ?? "Data tidak ditemukan",
        );
      }
    }

    throw Exception("Gagal mengambil detail hasil deteksi");
  }
}
