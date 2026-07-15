import 'package:flutter/material.dart';

import 'package:klasifikasi_penyakit_padi/screen/deteksi.dart';
import 'package:klasifikasi_penyakit_padi/screen/profil.dart';
import 'package:klasifikasi_penyakit_padi/screen/riwayat.dart';
import 'package:klasifikasi_penyakit_padi/screen/hasil_deteksi.dart';

import '../services/home_service.dart';
import '../services/hasil_deteksi_service.dart';
import '../utils/api.dart';
import '../utils/session.dart';
import 'login.dart';

class HomePage extends StatefulWidget {
  const HomePage({super.key});

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  bool isLoading = true;

  int totalDeteksi = 0;
  int bulanIni = 0;
  double akurasi = 0;

  String status = "";
  String nama = "";
  String role = "";

  List<dynamic> riwayat = [];

  @override
  void initState() {
    super.initState();
    loadUser();
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();

    // setiap kembali ke halaman ini data akan di-refresh
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) {
        loadUser(showLoading: false);
      }
    });
  }

  Future<void> loadUser({bool showLoading = true}) async {
    if (showLoading) {
      setState(() {
        isLoading = true;
      });
    }

    final userId = await Session.getUserId();

    if (userId == 0) {
      if (mounted) {
        setState(() {
          isLoading = false;
        });
      }
      return;
    }

    try {
      final result = await HomeService.getHome(userId!);

      if (result["success"] == true) {
        setState(() {
          nama = result["user"]["nama"] ?? "";
          role = result["user"]["role"] ?? "";

          totalDeteksi =
              int.tryParse(result["statistik"]["total_deteksi"].toString()) ??
                  0;

          bulanIni =
              int.tryParse(result["statistik"]["bulan_ini"].toString()) ?? 0;

          akurasi =
              double.tryParse(result["statistik"]["akurasi"].toString()) ?? 0;

          status = result["statistik"]["status"] ?? "";

          riwayat = List<dynamic>.from(
            result["riwayat"] ?? [],
          );

          isLoading = false;
        });
      } else {
        setState(() {
          isLoading = false;
        });
      }
    } catch (e) {
      debugPrint(e.toString());

      setState(() {
        isLoading = false;
      });
    }
  }

  Future<void> logout() async {
    await Session.logout();

    if (!mounted) return;

    Navigator.pushAndRemoveUntil(
      context,
      MaterialPageRoute(
        builder: (_) => const LoginPage(),
      ),
      (route) => false,
    );
  }

  Future<void> openDeteksi() async {
    await Navigator.push(
      context,
      MaterialPageRoute(
        builder: (_) => const DeteksiPage(),
      ),
    );

    // setelah kembali dari deteksi
    // homepage langsung refresh otomatis
    await loadUser(showLoading: false);
  }

  Future<void> openRiwayat() async {
    await Navigator.push(
      context,
      MaterialPageRoute(
        builder: (_) => const HistoryPage(),
      ),
    );

    await loadUser(showLoading: false);
  }

  Future<void> openProfil() async {
    await Navigator.push(
      context,
      MaterialPageRoute(
        builder: (_) => const ProfilePage(),
      ),
    );

    await loadUser(showLoading: false);
  }

  Future<void> openDetail(int deteksiId) async {
    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (_) => const Center(
        child: CircularProgressIndicator(),
      ),
    );

    try {
      final data = await HasilDeteksiService.getDetail(deteksiId);

      if (!mounted) return;

      Navigator.pop(context);

      await Navigator.push(
        context,
        MaterialPageRoute(
          builder: (_) => HasilDeteksiPage(
            data: data,
            source: "home",
          ),
        ),
      );

      await loadUser(showLoading: false);
    } catch (e) {
      if (mounted) {
        Navigator.pop(context);

        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              e.toString(),
            ),
          ),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xffF4F8F4),
      appBar: AppBar(
        elevation: 0,
        backgroundColor: Colors.white,
        automaticallyImplyLeading: false,
        title: const Text(
          "PadiDetect",
          style: TextStyle(
            color: Color(0xff1B5E20),
            fontWeight: FontWeight.bold,
          ),
        ),
        actions: [
          PopupMenuButton<String>(
            onSelected: (value) {
              if (value == "logout") {
                logout();
              }
            },
            child: Padding(
              padding: const EdgeInsets.only(right: 16),
              child: CircleAvatar(
                backgroundColor: const Color(0xff2E7D32),
                child: Text(
                  nama.isNotEmpty ? nama[0].toUpperCase() : "?",
                  style: const TextStyle(
                    color: Colors.white,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ),
            ),
            itemBuilder: (context) => [
              PopupMenuItem<String>(
                enabled: false,
                value: "info",
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Text(
                      nama,
                      style: const TextStyle(
                        fontWeight: FontWeight.bold,
                        fontSize: 15,
                      ),
                    ),
                    const SizedBox(height: 3),
                    Text(
                      role,
                      style: const TextStyle(
                        color: Colors.grey,
                      ),
                    ),
                  ],
                ),
              ),
              const PopupMenuDivider(),
              const PopupMenuItem<String>(
                value: "logout",
                child: Row(
                  children: [
                    Icon(Icons.logout),
                    SizedBox(width: 10),
                    Text("Logout"),
                  ],
                ),
              ),
            ],
          ),
        ],
      ),
      body: isLoading
          ? const Center(
              child: CircularProgressIndicator(),
            )
          : SingleChildScrollView(
              padding: const EdgeInsets.all(18),
              child: Column(
                children: [
                  //========================================================
                  // BANNER
                  //========================================================
                  Container(
                    width: double.infinity,
                    padding: const EdgeInsets.all(22),
                    decoration: BoxDecoration(
                      borderRadius: BorderRadius.circular(24),
                      gradient: const LinearGradient(
                        colors: [
                          Color(0xff1B5E20),
                          Color(0xff43A047),
                        ],
                      ),
                    ),
                    child: Row(
                      children: [
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              const Text(
                                "Selamat Datang 👋",
                                style: TextStyle(
                                  color: Colors.white70,
                                ),
                              ),
                              const SizedBox(height: 8),
                              Text(
                                nama,
                                style: const TextStyle(
                                  fontSize: 26,
                                  color: Colors.white,
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                              const SizedBox(height: 10),
                              const Text(
                                "Deteksi penyakit daun padi menggunakan Artificial Intelligence berbasis EfficientNet dan XGBoost.",
                                style: TextStyle(
                                  color: Colors.white,
                                  height: 1.5,
                                ),
                              ),
                            ],
                          ),
                        ),
                        Image.asset(
                          "lib/images/logo.png",
                          width: 90,
                          errorBuilder: (_, __, ___) {
                            return Container(
                              width: 90,
                              height: 90,
                              color: Colors.white24,
                              child: const Icon(
                                Icons.image_not_supported,
                                color: Colors.white,
                              ),
                            );
                          },
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 22),

                  //========================================================
                  // MENU
                  //========================================================
                  Row(
                    children: [
                      Expanded(
                        child: Container(
                          padding: const EdgeInsets.all(20),
                          decoration: BoxDecoration(
                            color: Colors.white,
                            borderRadius: BorderRadius.circular(20),
                            boxShadow: const [
                              BoxShadow(
                                blurRadius: 12,
                                color: Colors.black12,
                              )
                            ],
                          ),
                          child: Column(
                            children: [
                              const CircleAvatar(
                                radius: 30,
                                backgroundColor: Color(0xffE8F5E9),
                                child: Icon(
                                  Icons.camera_alt,
                                  color: Color(0xff2E7D32),
                                  size: 32,
                                ),
                              ),
                              const SizedBox(height: 15),
                              const Text(
                                "Ambil Foto",
                                style: TextStyle(
                                  fontWeight: FontWeight.bold,
                                  fontSize: 17,
                                ),
                              ),
                              const SizedBox(height: 8),
                              const Text(
                                "Deteksi langsung menggunakan kamera atau galeri",
                                textAlign: TextAlign.center,
                                style: TextStyle(
                                  color: Colors.grey,
                                ),
                              ),
                              const SizedBox(height: 18),
                              SizedBox(
                                width: double.infinity,
                                child: ElevatedButton.icon(
                                  style: ElevatedButton.styleFrom(
                                    backgroundColor: const Color(0xff2E7D32),
                                    minimumSize: const Size.fromHeight(45),
                                  ),
                                  onPressed: openDeteksi,
                                  icon: const Icon(Icons.camera_alt),
                                  label: const Text("Buka Kamera"),
                                ),
                              ),
                            ],
                          ),
                        ),
                      ),
                      const SizedBox(width: 16),
                      Expanded(
                        child: Container(
                          padding: const EdgeInsets.all(20),
                          decoration: BoxDecoration(
                            color: Colors.white,
                            borderRadius: BorderRadius.circular(20),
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
                                "Statistik Anda",
                                style: TextStyle(
                                  fontSize: 18,
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                              const SizedBox(height: 20),
                              _statItem(
                                "Total Deteksi",
                                totalDeteksi.toString(),
                              ),
                              _statItem(
                                "Bulan Ini",
                                bulanIni.toString(),
                              ),
                              _statItem(
                                "Akurasi",
                                totalDeteksi == 0
                                    ? "-"
                                    : "${akurasi.toStringAsFixed(2)} %",
                              ),
                              _statItem(
                                "Status",
                                status,
                              ),
                            ],
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 25),

                  //========================================================
                  // DETEKSI TERBARU
                  //========================================================
                  const Align(
                    alignment: Alignment.centerLeft,
                    child: Text(
                      "Deteksi Terbaru",
                      style: TextStyle(
                        fontSize: 22,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                  const SizedBox(height: 15),

                  if (riwayat.isEmpty)
                    Container(
                      width: double.infinity,
                      padding: const EdgeInsets.all(30),
                      decoration: BoxDecoration(
                        color: Colors.white,
                        borderRadius: BorderRadius.circular(20),
                      ),
                      child: const Column(
                        children: [
                          Icon(
                            Icons.history,
                            size: 70,
                            color: Colors.grey,
                          ),
                          SizedBox(height: 15),
                          Text(
                            "Belum ada riwayat deteksi",
                            style: TextStyle(
                              fontWeight: FontWeight.bold,
                              fontSize: 18,
                            ),
                          ),
                          SizedBox(height: 8),
                          Text(
                            "Silakan lakukan deteksi pertama Anda menggunakan kamera.",
                            textAlign: TextAlign.center,
                          ),
                        ],
                      ),
                    )
                  else
                    ListView.builder(
                      shrinkWrap: true,
                      physics: const NeverScrollableScrollPhysics(),
                      itemCount: riwayat.length,
                      itemBuilder: (context, index) {
                        final item = riwayat[index];

                        return Card(
                          elevation: 3,
                          margin: const EdgeInsets.only(bottom: 15),
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(18),
                          ),
                          child: ListTile(
                            leading: ClipRRect(
                              borderRadius: BorderRadius.circular(10),
                              child: Image.network(
                                "${Api.baseUrl}/uploads/${item["gambar"]}",
                                width: 60,
                                height: 60,
                                fit: BoxFit.cover,
                                errorBuilder: (_, __, ___) {
                                  return Image.asset(
                                    "lib/images/img1.jpg",
                                    width: 60,
                                    height: 60,
                                    fit: BoxFit.cover,
                                  );
                                },
                              ),
                            ),
                            title: Text(
                              item["penyakit"] ?? "Tidak diketahui",
                              style: const TextStyle(
                                fontWeight: FontWeight.bold,
                              ),
                            ),
                            subtitle: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                const SizedBox(height: 5),
                                Text(
                                  "Confidence : ${item["confidence"] ?? 0} %",
                                ),
                                Text(
                                  item["tanggal"] ?? "-",
                                ),
                              ],
                            ),
                            trailing: const Icon(
                              Icons.chevron_right,
                            ),
                            onTap: () {
                              openDetail(
                                item["deteksi_id"],
                              );
                            },
                          ),
                        );
                      },
                    ),
                  const SizedBox(height: 25),

                  SizedBox(
                    width: double.infinity,
                    child: OutlinedButton.icon(
                      onPressed: openRiwayat,
                      icon: const Icon(Icons.history),
                      label: const Text(
                        "Lihat Semua Riwayat",
                      ),
                    ),
                  ),
                  const SizedBox(height: 40),
                ],
              ),
            ),
      //========================================================
      // BOTTOM NAVIGATION
      //========================================================
      bottomNavigationBar: BottomNavigationBar(
        currentIndex: 0,
        selectedItemColor: const Color(0xff2E7D32),
        unselectedItemColor: Colors.grey,
        type: BottomNavigationBarType.fixed,
        items: const [
          BottomNavigationBarItem(
            icon: Icon(Icons.home),
            label: "Home",
          ),
          BottomNavigationBarItem(
            icon: Icon(Icons.history),
            label: "Riwayat",
          ),
          BottomNavigationBarItem(
            icon: Icon(Icons.camera_alt),
            label: "Deteksi",
          ),
          BottomNavigationBarItem(
            icon: Icon(Icons.person),
            label: "Profil",
          ),
        ],
        onTap: (index) async {
          switch (index) {
            case 0:
              await loadUser(showLoading: false);
              break;
            case 1:
              await Navigator.push(
                context,
                MaterialPageRoute(
                  builder: (_) => const HistoryPage(),
                ),
              );
              await loadUser(showLoading: false);
              break;
            case 2:
              await Navigator.push(
                context,
                MaterialPageRoute(
                  builder: (_) => const DeteksiPage(),
                ),
              );
              await loadUser(showLoading: false);
              break;
            case 3:
              await Navigator.push(
                context,
                MaterialPageRoute(
                  builder: (_) => const ProfilePage(),
                ),
              );
              await loadUser(showLoading: false);
              break;
          }
        },
      ),
    );
  }

  //========================================================
  // WIDGET STATISTIK
  //========================================================
  Widget _statItem(
    String title,
    String value,
  ) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 14),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Expanded(
            child: Text(
              title,
              style: const TextStyle(
                color: Colors.black87,
              ),
            ),
          ),
          Container(
            padding: const EdgeInsets.symmetric(
              horizontal: 10,
              vertical: 5,
            ),
            decoration: BoxDecoration(
              color: const Color(0xffE8F5E9),
              borderRadius: BorderRadius.circular(20),
            ),
            child: Text(
              value,
              style: const TextStyle(
                color: Color(0xff2E7D32),
                fontWeight: FontWeight.bold,
              ),
            ),
          ),
        ],
      ),
    );
  }
}
