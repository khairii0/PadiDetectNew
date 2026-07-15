import 'dart:convert';
import 'package:http/http.dart' as http;

import '../utils/api.dart';

class HistoryService {
  static Future<List> getHistory(int userId) async {
    final response = await http.get(
      Uri.parse("${Api.baseUrl}/mobile/history/$userId"),
    );

    print(response.body);

    if (response.statusCode == 200) {
      final json = jsonDecode(response.body);

      if (json["success"] == true) {
        return json["history"];
      }
    }

    return [];
  }
}
