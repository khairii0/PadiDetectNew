import 'dart:io';

import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';

import '../services/deteksi_service.dart';
import '../utils/session.dart';
import 'hasil_deteksi.dart';

class DeteksiPage extends StatefulWidget {
  const DeteksiPage({super.key});

  @override
  State<DeteksiPage> createState() => _DeteksiPageState();
}

class _DeteksiPageState extends State<DeteksiPage> {
  File? image;

  bool loading = false;

  final ImagePicker picker = ImagePicker();

  //==========================================================
  // CAMERA
  //==========================================================

  Future<void> openCamera() async {
    final XFile? picked = await picker.pickImage(
      source: ImageSource.camera,
      imageQuality: 90,
    );

    if (picked == null) return;

    setState(() {
      image = File(picked.path);
    });
  }

  //==========================================================
  // GALLERY
  //==========================================================

  Future<void> openGallery() async {
    final XFile? picked = await picker.pickImage(
      source: ImageSource.gallery,
      imageQuality: 90,
    );

    if (picked == null) return;

    setState(() {
      image = File(picked.path);
    });
  }

  //==========================================================
  // UPLOAD & DETEKSI
  //==========================================================

  Future<void> upload() async {
    if (image == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text("Silakan pilih gambar terlebih dahulu"),
        ),
      );
      return;
    }

    final int? userId = await Session.getUserId();

    if (userId == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text("Session habis, silakan login kembali"),
        ),
      );
      return;
    }

    setState(() {
      loading = true;
    });

    try {
      final Map<String, dynamic> result = await DeteksiService.deteksi(
        userId: userId,
        imagePath: image!.path,
      );

      if (!mounted) return;

      if (result["success"] == true) {
        Navigator.push(
          context,
          MaterialPageRoute(
            builder: (_) => HasilDeteksiPage(
              data: result["data"],
            ),
          ),
        );
      } else {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              result["message"] ?? "Deteksi gagal",
            ),
          ),
        );
      }
    } catch (e) {
      if (!mounted) return;

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            e.toString(),
          ),
        ),
      );
    } finally {
      if (mounted) {
        setState(() {
          loading = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xffF4F8F4),
      appBar: AppBar(
        title: const Text("Deteksi Penyakit"),
        backgroundColor: const Color(0xff2E7D32),
        foregroundColor: Colors.white,
        centerTitle: true,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            const Text(
              "Upload Foto Daun Padi",
              style: TextStyle(
                fontSize: 22,
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 8),
            const Text(
              "Ambil gambar menggunakan kamera atau pilih dari galeri untuk dilakukan deteksi penyakit.",
              style: TextStyle(
                color: Colors.grey,
                height: 1.5,
              ),
            ),
            const SizedBox(height: 25),
            Container(
              height: 320,
              decoration: BoxDecoration(
                color: Colors.white,
                borderRadius: BorderRadius.circular(20),
                border: Border.all(
                  color: Colors.green.shade300,
                  width: 2,
                ),
              ),
              child: image == null
                  ? Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: const [
                        Icon(
                          Icons.image,
                          size: 90,
                          color: Colors.grey,
                        ),
                        SizedBox(height: 15),
                        Text(
                          "Belum ada gambar",
                          style: TextStyle(
                            fontSize: 18,
                            color: Colors.grey,
                          ),
                        ),
                      ],
                    )
                  : ClipRRect(
                      borderRadius: BorderRadius.circular(18),
                      child: Image.file(
                        image!,
                        width: double.infinity,
                        fit: BoxFit.cover,
                      ),
                    ),
            ),
            const SizedBox(height: 25),
            Row(
              children: [
                Expanded(
                  child: ElevatedButton.icon(
                    onPressed: loading ? null : openCamera,
                    style: ElevatedButton.styleFrom(
                      backgroundColor: const Color(0xff2E7D32),
                      minimumSize: const Size.fromHeight(52),
                    ),
                    icon: const Icon(
                      Icons.camera_alt,
                      color: Colors.white,
                    ),
                    label: const Text(
                      "Kamera",
                      style: TextStyle(
                        color: Colors.white,
                      ),
                    ),
                  ),
                ),
                const SizedBox(width: 15),
                Expanded(
                  child: OutlinedButton.icon(
                    onPressed: loading ? null : openGallery,
                    style: OutlinedButton.styleFrom(
                      minimumSize: const Size.fromHeight(52),
                    ),
                    icon: const Icon(Icons.photo),
                    label: const Text("Galeri"),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 25),
            SizedBox(
              height: 55,
              child: ElevatedButton(
                onPressed: loading ? null : upload,
                style: ElevatedButton.styleFrom(
                  backgroundColor: const Color(0xff1B5E20),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(14),
                  ),
                ),
                child: loading
                    ? const SizedBox(
                        width: 28,
                        height: 28,
                        child: CircularProgressIndicator(
                          strokeWidth: 3,
                          color: Colors.white,
                        ),
                      )
                    : const Text(
                        "DETEKSI PENYAKIT",
                        style: TextStyle(
                          color: Colors.white,
                          fontSize: 16,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
              ),
            ),
            const SizedBox(height: 15),
            const Card(
              elevation: 2,
              child: Padding(
                padding: EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Icon(
                          Icons.info,
                          color: Colors.green,
                        ),
                        SizedBox(width: 10),
                        Text(
                          "Tips Foto",
                          style: TextStyle(
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                      ],
                    ),
                    SizedBox(height: 12),
                    Text(
                      "• Gunakan pencahayaan yang cukup",
                    ),
                    SizedBox(height: 5),
                    Text(
                      "• Fokuskan kamera pada daun padi",
                    ),
                    SizedBox(height: 5),
                    Text(
                      "• Hindari gambar yang buram",
                    ),
                    SizedBox(height: 5),
                    Text(
                      "• Pastikan hanya satu daun yang dominan",
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 25),
          ],
        ),
      ),
    );
  }
}
