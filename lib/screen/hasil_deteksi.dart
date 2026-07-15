import 'package:flutter/material.dart';

import '../utils/api.dart';
import 'homepage.dart';

class HasilDeteksiPage extends StatelessWidget {
  final Map<String, dynamic> data;

  /// source:
  /// deteksi
  /// history
  /// home

  final String source;

  const HasilDeteksiPage({
    super.key,
    required this.data,
    this.source = "deteksi",
  });

  @override
  Widget build(BuildContext context) {
    final String gambar = data["gambar"] ?? "";

    final String imageUrl =
        gambar.isEmpty ? "" : "${Api.baseUrl}/uploads/$gambar";

    final String penyakit = data["hasil_deteksi"] ?? "-";

    final double confidence = (data["confidence"] as num?)?.toDouble() ?? 0;

    final String deskripsi = data["deskripsi"] ?? "-";

    final String gejala = data["gejala"] ?? "-";

    final String pengendalianKimia = data["pengendalian_kimia"] ?? "-";

    final String pengendalianAlami = data["pengendalian_alami"] ?? "-";

    final String pencegahan = data["pencegahan"] ?? "-";

    return Scaffold(
      backgroundColor: const Color(0xffF4F8F4),
      appBar: AppBar(
        elevation: 0,
        centerTitle: true,
        backgroundColor: const Color(0xff2E7D32),
        foregroundColor: Colors.white,
        title: const Text(
          "Hasil Deteksi",
        ),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(18),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // GAMBAR

            ClipRRect(
              borderRadius: BorderRadius.circular(22),
              child: gambar.isEmpty
                  ? Container(
                      height: 240,
                      color: Colors.grey.shade300,
                      child: const Center(
                        child: Icon(
                          Icons.image_not_supported,
                          size: 80,
                        ),
                      ),
                    )
                  : Image.network(
                      imageUrl,
                      width: double.infinity,
                      height: 240,
                      fit: BoxFit.cover,
                      errorBuilder: (_, __, ___) {
                        return Container(
                          height: 240,
                          color: Colors.grey.shade300,
                          child: const Center(
                            child: Icon(
                              Icons.broken_image,
                              size: 80,
                              color: Colors.grey,
                            ),
                          ),
                        );
                      },
                    ),
            ),

            const SizedBox(height: 22),

            // HASIL DETEKSI
            Container(
              width: double.infinity,
              padding: const EdgeInsets.all(22),
              decoration: BoxDecoration(
                color: Colors.white,
                borderRadius: BorderRadius.circular(22),
                boxShadow: const [
                  BoxShadow(
                    blurRadius: 12,
                    color: Colors.black12,
                  )
                ],
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    "Hasil Identifikasi",
                    style: TextStyle(
                      color: Colors.grey,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    penyakit,
                    style: const TextStyle(
                      fontSize: 27,
                      fontWeight: FontWeight.bold,
                      color: Color(0xff2E7D32),
                    ),
                  ),
                  const SizedBox(height: 25),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      const Text(
                        "Confidence",
                        style: TextStyle(
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                      Text(
                        "${confidence.toStringAsFixed(2)} %",
                        style: const TextStyle(
                          fontWeight: FontWeight.bold,
                          color: Color(0xff2E7D32),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 10),
                  ClipRRect(
                    borderRadius: BorderRadius.circular(10),
                    child: LinearProgressIndicator(
                      value: confidence / 100,
                      minHeight: 10,
                      backgroundColor: Colors.grey.shade300,
                      color: const Color(0xff2E7D32),
                    ),
                  ),
                ],
              ),
            ),

            const SizedBox(height: 20),

            _buildCard(
              title: "Deskripsi Penyakit",
              icon: Icons.description,
              color: Colors.blue,
              content: deskripsi,
            ),

            const SizedBox(height: 18),

            _buildCard(
              title: "Gejala",
              icon: Icons.coronavirus,
              color: Colors.orange,
              content: gejala,
            ),

            const SizedBox(height: 18),

            _buildCard(
              title: "Pengendalian Kimia",
              icon: Icons.science,
              color: Colors.red,
              content: pengendalianKimia,
            ),

            const SizedBox(height: 18),

            _buildCard(
              title: "Pengendalian Alami",
              icon: Icons.eco,
              color: Colors.green,
              content: pengendalianAlami,
            ),

            const SizedBox(height: 18),

            _buildCard(
              title: "Pencegahan",
              icon: Icons.health_and_safety,
              color: Colors.indigo,
              content: pencegahan,
            ),

            const SizedBox(height: 30),

            // BUTTON UTAMA - KEMBALI BERDASARKAN SOURCE
            SizedBox(
              width: double.infinity,
              height: 55,
              child: ElevatedButton.icon(
                style: ElevatedButton.styleFrom(
                  backgroundColor: const Color(0xff2E7D32),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(15),
                  ),
                ),
                onPressed: () {
                  Navigator.pop(context);
                },
                icon: Icon(
                  source == "deteksi"
                      ? Icons.camera_alt
                      : source == "history"
                          ? Icons.history
                          : Icons.home,
                  color: Colors.white,
                ),
                label: Text(
                  source == "deteksi"
                      ? "Deteksi Lagi"
                      : source == "history"
                          ? "Kembali ke Riwayat"
                          : "Kembali ke Homepage",
                  style: const TextStyle(
                    color: Colors.white,
                    fontWeight: FontWeight.bold,
                    fontSize: 16,
                  ),
                ),
              ),
            ),

            const SizedBox(height: 15),

            // BUTTON KEMBALI KE HOME
            SizedBox(
              width: double.infinity,
              height: 55,
              child: OutlinedButton.icon(
                style: OutlinedButton.styleFrom(
                  side: const BorderSide(
                    color: Color(0xff2E7D32),
                  ),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(15),
                  ),
                ),
                onPressed: () {
                  // Navigasi ke HomePage
                  Navigator.pushAndRemoveUntil(
                    context,
                    MaterialPageRoute(
                      builder: (_) => const HomePage(),
                    ),
                    (route) => false,
                  );
                },
                icon: const Icon(
                  Icons.home,
                  color: Color(0xff2E7D32),
                ),
                label: const Text(
                  "Kembali ke Home",
                  style: TextStyle(
                    color: Color(0xff2E7D32),
                    fontWeight: FontWeight.bold,
                    fontSize: 16,
                  ),
                ),
              ),
            ),

            const SizedBox(height: 30),
          ],
        ),
      ),
    );
  }

  // CARD WIDGET
  Widget _buildCard({
    required String title,
    required IconData icon,
    required Color color,
    required String content,
  }) {
    return Card(
      elevation: 2,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(20),
      ),
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(
                  icon,
                  color: color,
                ),
                const SizedBox(width: 10),
                Text(
                  title,
                  style: const TextStyle(
                    fontWeight: FontWeight.bold,
                    fontSize: 18,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 15),
            Text(
              content,
              style: const TextStyle(
                fontSize: 15,
                height: 1.7,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
