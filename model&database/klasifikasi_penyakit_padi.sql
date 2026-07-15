-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Waktu pembuatan: 15 Jul 2026 pada 06.02
-- Versi server: 10.4.32-MariaDB
-- Versi PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `klasifikasi_penyakit_padi`
--

-- --------------------------------------------------------

--
-- Struktur dari tabel `penyakit`
--

CREATE TABLE `penyakit` (
  `penyakit_id` int(11) NOT NULL,
  `nama_penyakit` varchar(50) NOT NULL,
  `deskripsi` text DEFAULT NULL,
  `gejala` text DEFAULT NULL,
  `pengendalian_kimia` text DEFAULT NULL,
  `pengendalian_alami` text DEFAULT NULL,
  `pencegahan` text DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime DEFAULT NULL ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data untuk tabel `penyakit`
--

INSERT INTO `penyakit` (`penyakit_id`, `nama_penyakit`, `deskripsi`, `gejala`, `pengendalian_kimia`, `pengendalian_alami`, `pencegahan`, `created_at`, `updated_at`) VALUES
(1, 'Leaf Blast', 'Penyakit yang disebabkan oleh jamur Pyricularia oryzae. Menyerang daun, batang, dan malai padi.', 'Bercak berbentuk belah ketupat atau seperti mata ikan dengan tepi coklat kemerahan dan pusat abu-abu.', 'Gunakan fungisida berbahan aktif tricyclazole, isoprothiolane, atau kasugamycin.', 'Gunakan varietas tahan, jaga jarak tanam, kurangi pemupukan nitrogen berlebih.', 'Rendam benih dalam air panas, gunakan benih bersertifikat, aplikasi silika.', '2026-06-09 17:49:14', NULL),
(2, 'Brown Spot', 'Penyakit yang disebabkan oleh jamur Cochliobolus miyabeanus. Umum terjadi pada lahan kekurangan nutrisi.', 'Bercak coklat berbentuk bulat hingga oval pada daun, sering disertai halo kuning.', 'Fungisida berbahan aktif mancozeb, propiconazole, atau difenoconazole.', 'Perbaiki drainase tanah, gunakan kompos, aplikasi pupuk kalium.', 'Gunakan benih sehat, aplikasi kalium yang cukup, jaga kebersihan lahan.', '2026-06-09 17:49:14', NULL),
(3, 'Bacterial Leaf Blight', 'Penyakit bakteri yang disebabkan oleh Xanthomonas oryzae. Sangat merusak pada musim hujan.', 'Daun menguning dan layu seperti terbakar, dimulai dari tepi daun.', 'Bakterisida berbahan aktif tembaga hidroksida atau streptomisin sulfat.', 'Drainase yang baik, hindari genangan air, jangan gunakan pupuk nitrogen berlebih.', 'Gunakan varietas tahan, benih bebas penyakit, aplikasi bakterisida alami.', '2026-06-09 17:49:14', NULL),
(4, 'Leaf Scald', 'Penyakit jamur yang disebabkan oleh Microdochium oryzae. Sering pada musim hujan.', 'Bercak keabu-abuan dengan tepi coklat, bentuk memanjang seperti terbakar.', 'Fungisida berbahan aktif propiconazole, tebuconazole, atau hexaconazole.', 'Perbaiki sirkulasi udara, hindari kepadatan tanaman, buang daun terinfeksi.', 'Gunakan jarak tanam yang sesuai, jaga kebersihan lahan, rotasi tanaman.', '2026-06-09 17:49:14', NULL),
(5, 'Sheath Blight', 'Penyakit jamur Rhizoctonia solani. Menyerang pelepah daun dan batang padi.', 'Bercak pada pelepah daun berbentuk oval tidak beraturan dengan tepi coklat dan pusat abu-abu.', 'Fungisida berbahan aktif validamycin, hexaconazole, atau propiconazole.', 'Hindari pemupukan nitrogen berlebih, jaga jarak tanam, buang daun terinfeksi.', 'Gunakan benih sehat, aplikasi pupuk seimbang, sanitasi lahan.', '2026-06-09 17:49:14', NULL),
(6, 'Healthy', 'Tanaman padi dalam kondisi sehat tanpa gejala penyakit.', 'Daun berwarna hijau segar, tidak ada bercak atau kelainan pada daun.', 'Tidak diperlukan pengendalian kimia.', 'Pertahankan kondisi tanaman dengan perawatan rutin.', 'Lakukan perawatan rutin seperti pemupukan berimbang dan pengairan yang baik.', '2026-06-09 17:49:14', NULL);

-- --------------------------------------------------------

--
-- Struktur dari tabel `riwayat_deteksi`
--

CREATE TABLE `riwayat_deteksi` (
  `deteksi_id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `penyakit_id` int(11) DEFAULT NULL,
  `penyakit_terdeteksi` varchar(50) NOT NULL,
  `tingkat_keyakinan` decimal(5,2) NOT NULL CHECK (`tingkat_keyakinan` >= 0 and `tingkat_keyakinan` <= 100),
  `tingkat_keparahan` enum('Ringan','Sedang','Berat') DEFAULT NULL,
  `waktu_deteksi` datetime DEFAULT current_timestamp(),
  `gambar` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data untuk tabel `riwayat_deteksi`
--

INSERT INTO `riwayat_deteksi` (`deteksi_id`, `user_id`, `penyakit_id`, `penyakit_terdeteksi`, `tingkat_keyakinan`, `tingkat_keparahan`, `waktu_deteksi`, `gambar`) VALUES
(1, 2, 1, 'Leaf Blast', 92.50, 'Sedang', '2026-06-11 11:15:33', 'sample_leaf_blast_001.jpg'),
(6, 4, 6, 'Healthy', 99.93, 'Ringan', '2026-06-28 14:04:36', '782e6022f03d45b2b2c417876eb58973.jpg'),
(7, 4, 5, 'Sheath Blight', 98.19, 'Ringan', '2026-06-28 14:06:07', '46642be49be44cb891ded64c7bc4b5b6.jpg'),
(8, 4, 5, 'Sheath Blight', 98.19, 'Ringan', '2026-06-28 14:08:02', '4cba54b30c004c418aac88c57261c5b9.jpg'),
(9, 4, 6, 'Healthy', 99.93, 'Ringan', '2026-06-28 14:08:13', 'bc5197e0c17b4b76b811e7e0fa36a4b2.jpg'),
(10, 4, 6, 'Healthy', 99.93, 'Ringan', '2026-06-28 14:18:08', '9f6a2b057ada44118849439ed4a26995.jpg'),
(11, 4, 6, 'Healthy', 99.93, 'Ringan', '2026-06-28 14:18:23', '4a8f7de0d7854342abb6b963974482a4.jpg'),
(12, 4, 5, 'Sheath Blight', 98.19, 'Ringan', '2026-06-28 14:18:32', 'f21a67c921864bcca558ffdf3d4c45e4.jpg'),
(13, 4, 5, 'Sheath Blight', 98.19, 'Ringan', '2026-07-01 08:17:50', '998e2b373c4b4baa89a18ac6e1d65cab.jpg'),
(14, 4, 6, 'Healthy', 99.93, 'Ringan', '2026-07-01 08:28:22', '5d607261dbe64d92ab504d4004ad7c85.jpg'),
(15, 21, 6, 'Healthy', 99.93, 'Ringan', '2026-07-10 19:42:42', '2598815fd90f47b394295b26b4008c20.jpg'),
(16, 21, 3, 'Bacterial Leaf Blight', 97.19, 'Ringan', '2026-07-10 19:43:14', '9c3f3eff1aaa4601a7aaae162b839595.jpg'),
(17, 21, 2, 'Brown Spot', 99.67, 'Ringan', '2026-07-10 19:43:32', '35e058f9ab3043699321a53e9adfe267.jpg'),
(18, 21, 1, 'Leaf Blast', 97.90, 'Ringan', '2026-07-10 22:59:50', 'a252cd91af704248a4d7be94ee7e70a5.jpg'),
(19, 21, 4, 'Leaf Scald', 96.76, 'Ringan', '2026-07-10 23:00:13', 'adb9859e79fd475eb3801c646b764458.jpg'),
(20, 21, 5, 'Sheath Blight', 46.85, 'Berat', '2026-07-10 23:00:33', '1b52e63b83e544e7b0a8ec4471b104cb.jpg'),
(21, 21, 5, 'Sheath Blight', 98.37, 'Ringan', '2026-07-10 23:00:45', '980d68685bcb4491959b0fed6fc9df27.jpg'),
(22, 21, 5, 'Sheath Blight', 46.85, 'Berat', '2026-07-10 23:55:26', 'f9041c7800cf45a3a20a7670fa5984be.jpg'),
(23, 21, 5, 'Sheath Blight', 81.42, 'Sedang', '2026-07-11 00:11:41', '8bd9a0c1aef14bec825555b842071fce.jpg'),
(24, 28, 5, 'Sheath Blight', 99.66, 'Ringan', '2026-07-13 15:08:35', '50b432814fa840099adb1c9d0f0f4253.jpg'),
(25, 28, 3, 'Bacterial Leaf Blight', 97.19, 'Ringan', '2026-07-13 15:21:20', '7b763e996f564a5f92089ae08881918a.jpg'),
(26, 28, 3, 'Bacterial Leaf Blight', 81.31, 'Sedang', '2026-07-13 15:30:10', 'd158e21a25a54f95aa448d9d0ac0c72a.jpg'),
(27, 28, 4, 'Leaf Scald', 99.45, 'Ringan', '2026-07-13 15:49:35', '72b369e288474e7896ed1ed81537143a.jpg'),
(28, 28, 6, 'Healthy', 58.89, 'Berat', '2026-07-13 15:52:01', '7fc72a27e0c64f20bebc9ab839938e78.jpg'),
(30, 35, 3, 'Bacterial Leaf Blight', 97.19, 'Ringan', '2026-07-15 09:25:43', 'f38b71b080e74fff8c25125bb14cc7f5.jpg'),
(31, 35, 6, 'Healthy', 99.83, 'Ringan', '2026-07-15 09:26:08', '21ba730aec3949378b032328bfda84a4.jpg'),
(32, 35, 6, 'Healthy', 87.04, 'Ringan', '2026-07-15 09:26:52', '2091cd7b4f254d499e8feabca061bde6.jpg'),
(33, 35, 2, 'Brown Spot', 99.35, 'Ringan', '2026-07-15 09:31:02', 'c08cbf100ece49669c54de73023bdedc.jpg'),
(34, 35, 3, 'Bacterial Leaf Blight', 59.66, 'Berat', '2026-07-15 09:50:31', '6dda5ef3d70f4a8cb0132897ab17bf97.jpg'),
(35, 35, 5, 'Sheath Blight', 99.39, 'Ringan', '2026-07-15 09:51:12', '343de9841c0a427a9efbbf959638145c.jpg'),
(36, 35, 4, 'Leaf Scald', 99.45, 'Ringan', '2026-07-15 09:53:51', '68d0dd8a62714f3da266fc665ea7f630.jpg'),
(37, 35, 3, 'Bacterial Leaf Blight', 97.19, 'Ringan', '2026-07-15 10:01:48', 'c6d784d14ffb4281a4162492cf79c1b3.jpg'),
(38, 35, 5, 'Sheath Blight', 65.47, 'Sedang', '2026-07-15 10:02:38', '9f865a9441754ac988b51e41be4cc4af.jpg'),
(39, 35, 2, 'Brown Spot', 79.24, 'Sedang', '2026-07-15 10:03:15', 'e6fe8c8e5a8046e8bd638518b9e079f9.jpg'),
(40, 35, 2, 'Brown Spot', 34.29, 'Berat', '2026-07-15 10:05:02', '434f425265a9497d94978645d55157c2.jpg'),
(41, 35, 6, 'Healthy', 99.83, 'Ringan', '2026-07-15 10:05:35', '401a8efe136c4a1e9a0cffeaa1d60669.jpg'),
(42, 35, 5, 'Sheath Blight', 77.26, 'Sedang', '2026-07-15 10:06:22', 'c9c0cc2777554f1bb5e9e51f5c025521.jpg'),
(43, 35, 6, 'Healthy', 59.26, 'Berat', '2026-07-15 10:18:41', '3c18584bb3a549c1815442a691b74b88.jpg'),
(44, 35, 6, 'Healthy', 66.56, 'Sedang', '2026-07-15 10:29:35', 'e1754bc77df9462e8bf612ba74bcea5a.jpg');

-- --------------------------------------------------------

--
-- Struktur dari tabel `users`
--

CREATE TABLE `users` (
  `user_id` int(11) NOT NULL,
  `username` varchar(20) NOT NULL,
  `password` varchar(255) NOT NULL,
  `nama_lengkap` varchar(30) NOT NULL,
  `email` varchar(30) NOT NULL,
  `nomor_telepon` varchar(15) DEFAULT NULL,
  `role` enum('petani','admin') NOT NULL DEFAULT 'petani',
  `alamat` varchar(40) DEFAULT NULL,
  `created_at` datetime DEFAULT current_timestamp(),
  `updated_at` datetime DEFAULT NULL ON UPDATE current_timestamp(),
  `is_verified` tinyint(1) DEFAULT 0,
  `otp_code` varchar(6) DEFAULT NULL,
  `otp_expired` datetime DEFAULT NULL,
  `reset_otp` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data untuk tabel `users`
--

INSERT INTO `users` (`user_id`, `username`, `password`, `nama_lengkap`, `email`, `nomor_telepon`, `role`, `alamat`, `created_at`, `updated_at`, `is_verified`, `otp_code`, `otp_expired`, `reset_otp`) VALUES
(2, 'Budi', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.VTtYjKQpEZnx5i', 'Budii', 'Budi123@gmail.com', '081234567890', 'petani', 'Desa Sukamaju, Kecamatan Makmur, Kabupat', '2026-06-11 11:14:03', '2026-06-11 11:15:00', 0, NULL, NULL, NULL),
(4, 'kha123', '$2b$12$2vl/oERQepN8NH21h2ggruEv2fEkChBpD8sfTF5DKXLuC1L4XiypC', 'khaaa', 'kha@gmail.com', '081275943167', 'petani', 'padang', '2026-06-27 14:46:27', NULL, 0, NULL, NULL, NULL),
(21, 'Rahmat', '$2b$12$uUMSzzfpG.QjEgBwausntuJSCcByx8pyCK16382Oqw6IrX/6uIwTK', 'Pak Rahmat', 'rahmat123@gmail.com', '081268629531', 'petani', 'Kota Padang', '2026-07-10 19:40:14', '2026-07-10 19:40:14', 0, NULL, NULL, NULL),
(28, 'Ujangg', '$2b$12$3MYzgjKTj6bYW9MCtiFaZeTkGSLv716pQY90nAyn5nimlTwvyzfH2', 'Pak Ujang', 'ujangg123@gmail.com', '081276917253', 'petani', 'Padang', '2026-07-13 15:06:49', '2026-07-13 15:06:49', 0, NULL, NULL, NULL),
(35, 'aji', '$2b$12$gPOLDsePB8V3oppcyCA4WuywiLipU5RNAewDAgWZ97MMRbvvWh1xG', 'Pak Aji', 'aji123@gmail.com', '081275059613', 'petani', 'Kota Padang', '2026-07-15 09:20:55', '2026-07-15 09:20:55', 0, NULL, NULL, NULL),
(38, 'admin', '$2b$12$CzicPlEr.QkHWcK96cD0ReljJXopb604fxainOMrTXEK2rMjtWocG', 'Administrator', 'admin@padidetect.com', NULL, 'admin', NULL, '2026-07-15 09:38:03', '2026-07-15 09:38:03', 0, NULL, NULL, NULL),
(40, 'petani', '$2b$12$fjTplRPUhZBWG08djIPbGuA3oUxUSzusES7bUPqCcajIAqCDBgLXe', 'Petani Contoh', 'petani@example.com', NULL, 'petani', NULL, '2026-07-15 09:49:47', '2026-07-15 09:49:47', 0, NULL, NULL, NULL),
(41, 'fajar', '$2b$12$zsyOa2CXIiDCENBlAEyU3OuX/4TaP8E/Av8ewUjOUbenNMDqMJhfK', 'fajrotul khairi', 'fajrotulkhairiii@gmail.com', NULL, 'admin', NULL, '2026-07-15 09:58:46', '2026-07-15 09:59:33', 1, NULL, NULL, NULL);

--
-- Indexes for dumped tables
--

--
-- Indeks untuk tabel `penyakit`
--
ALTER TABLE `penyakit`
  ADD PRIMARY KEY (`penyakit_id`);

--
-- Indeks untuk tabel `riwayat_deteksi`
--
ALTER TABLE `riwayat_deteksi`
  ADD PRIMARY KEY (`deteksi_id`),
  ADD KEY `user_id` (`user_id`),
  ADD KEY `penyakit_id` (`penyakit_id`);

--
-- Indeks untuk tabel `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`user_id`),
  ADD UNIQUE KEY `username` (`username`),
  ADD UNIQUE KEY `email` (`email`);

--
-- AUTO_INCREMENT untuk tabel yang dibuang
--

--
-- AUTO_INCREMENT untuk tabel `penyakit`
--
ALTER TABLE `penyakit`
  MODIFY `penyakit_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=15;

--
-- AUTO_INCREMENT untuk tabel `riwayat_deteksi`
--
ALTER TABLE `riwayat_deteksi`
  MODIFY `deteksi_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=45;

--
-- AUTO_INCREMENT untuk tabel `users`
--
ALTER TABLE `users`
  MODIFY `user_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=42;

--
-- Ketidakleluasaan untuk tabel pelimpahan (Dumped Tables)
--

--
-- Ketidakleluasaan untuk tabel `riwayat_deteksi`
--
ALTER TABLE `riwayat_deteksi`
  ADD CONSTRAINT `riwayat_deteksi_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `riwayat_deteksi_ibfk_2` FOREIGN KEY (`penyakit_id`) REFERENCES `penyakit` (`penyakit_id`) ON DELETE CASCADE ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
