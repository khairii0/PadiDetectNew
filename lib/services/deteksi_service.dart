import 'dart:convert';
import 'package:http/http.dart' as http;

import '../utils/api.dart';

class DeteksiService {
  static Future<Map<String, dynamic>> deteksi({
    required int userId,
    required String imagePath,
  }) async {
    var request = http.MultipartRequest(
      "POST",
      Uri.parse("${Api.baseUrl}/mobile/detect"),
    );

    request.fields["user_id"] = userId.toString();

    request.files.add(
      await http.MultipartFile.fromPath(
        "image",
        imagePath,
      ),
    );

    final response = await request.send();

    final body = await response.stream.bytesToString();

    print("STATUS : ${response.statusCode}");
    print("BODY : $body");

    return jsonDecode(body);
  }
}
