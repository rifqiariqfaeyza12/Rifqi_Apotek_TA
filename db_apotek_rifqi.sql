-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Jan 19, 2026 at 01:32 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `db_apotek_rifqi`
--

-- --------------------------------------------------------

--
-- Table structure for table `detail_resep_rifqi`
--

CREATE TABLE `detail_resep_rifqi` (
  `id_detail_resep_rifqi` int(11) NOT NULL,
  `id_resep_rifqi` int(11) DEFAULT NULL,
  `id_obat_rifqi` int(11) DEFAULT NULL,
  `jumlah_rifqi` int(11) DEFAULT NULL,
  `aturan_pakai_rifqi` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `dokter_rifqi`
--

CREATE TABLE `dokter_rifqi` (
  `id_dokter_rifqi` int(11) NOT NULL,
  `nama_dokter_rifqi` varchar(100) DEFAULT NULL,
  `spesialis_rifqi` varchar(100) DEFAULT NULL,
  `no_telp_rifqi` varchar(20) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `obat_rifqi`
--

CREATE TABLE `obat_rifqi` (
  `id_obat_rifqi` int(11) NOT NULL,
  `nama_obat_rifqi` varchar(100) DEFAULT NULL,
  `jenis_obat_rifqi` varchar(50) DEFAULT NULL,
  `stok_rifqi` int(11) DEFAULT NULL,
  `harga_rifqi` decimal(10,2) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `pasien_rifqi`
--

CREATE TABLE `pasien_rifqi` (
  `id_pasien_rifqi` int(11) NOT NULL,
  `nama_pasien_rifqi` varchar(100) DEFAULT NULL,
  `alamat_rifqi` text DEFAULT NULL,
  `no_telp_rifqi` varchar(20) DEFAULT NULL,
  `umur_rifqi` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `resep_rifqi`
--

CREATE TABLE `resep_rifqi` (
  `id_resep_rifqi` int(11) NOT NULL,
  `id_pasien_rifqi` int(11) DEFAULT NULL,
  `id_dokter_rifqi` int(11) DEFAULT NULL,
  `tanggal_resep_rifqi` date DEFAULT NULL,
  `keterangan_rifqi` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `transaksi_rifqi`
--

CREATE TABLE `transaksi_rifqi` (
  `id_transaksi_rifqi` int(11) NOT NULL,
  `id_resep_rifqi` int(11) DEFAULT NULL,
  `total_harga_rifqi` decimal(12,2) DEFAULT NULL,
  `tanggal_transaksi_rifqi` date DEFAULT NULL,
  `metode_pembayaran_rifqi` varchar(50) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `users_rifqi`
--

CREATE TABLE `users_rifqi` (
  `id_user_rifqi` int(11) NOT NULL,
  `nama_user_rifqi` varchar(100) DEFAULT NULL,
  `username_rifqi` varchar(50) DEFAULT NULL,
  `password_rifqi` varchar(255) DEFAULT NULL,
  `role_rifqi` enum('admin','apoteker','dokter','customer') DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `users_rifqi`
--

INSERT INTO `users_rifqi` (`id_user_rifqi`, `nama_user_rifqi`, `username_rifqi`, `password_rifqi`, `role_rifqi`) VALUES
(1, 'Admin', 'admin@gmail.com', 'AdMin12', 'admin'),
(2, 'Apoteker', 'apoteker@gmail.com', 'APotker11', 'apoteker'),
(3, 'Dokter', 'dokter@gmail.com', 'DokTER1#', 'dokter'),
(4, 'Customer', 'RifqiAriq@gmail.com', 'RifqiARRiq1#', 'customer');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `detail_resep_rifqi`
--
ALTER TABLE `detail_resep_rifqi`
  ADD PRIMARY KEY (`id_detail_resep_rifqi`),
  ADD KEY `id_resep_rifqi` (`id_resep_rifqi`),
  ADD KEY `id_obat_rifqi` (`id_obat_rifqi`);

--
-- Indexes for table `dokter_rifqi`
--
ALTER TABLE `dokter_rifqi`
  ADD PRIMARY KEY (`id_dokter_rifqi`);

--
-- Indexes for table `obat_rifqi`
--
ALTER TABLE `obat_rifqi`
  ADD PRIMARY KEY (`id_obat_rifqi`);

--
-- Indexes for table `pasien_rifqi`
--
ALTER TABLE `pasien_rifqi`
  ADD PRIMARY KEY (`id_pasien_rifqi`);

--
-- Indexes for table `resep_rifqi`
--
ALTER TABLE `resep_rifqi`
  ADD PRIMARY KEY (`id_resep_rifqi`),
  ADD KEY `id_pasien_rifqi` (`id_pasien_rifqi`),
  ADD KEY `id_dokter_rifqi` (`id_dokter_rifqi`);

--
-- Indexes for table `transaksi_rifqi`
--
ALTER TABLE `transaksi_rifqi`
  ADD PRIMARY KEY (`id_transaksi_rifqi`),
  ADD KEY `id_resep_rifqi` (`id_resep_rifqi`);

--
-- Indexes for table `users_rifqi`
--
ALTER TABLE `users_rifqi`
  ADD PRIMARY KEY (`id_user_rifqi`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `detail_resep_rifqi`
--
ALTER TABLE `detail_resep_rifqi`
  MODIFY `id_detail_resep_rifqi` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `dokter_rifqi`
--
ALTER TABLE `dokter_rifqi`
  MODIFY `id_dokter_rifqi` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `obat_rifqi`
--
ALTER TABLE `obat_rifqi`
  MODIFY `id_obat_rifqi` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `pasien_rifqi`
--
ALTER TABLE `pasien_rifqi`
  MODIFY `id_pasien_rifqi` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `resep_rifqi`
--
ALTER TABLE `resep_rifqi`
  MODIFY `id_resep_rifqi` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `transaksi_rifqi`
--
ALTER TABLE `transaksi_rifqi`
  MODIFY `id_transaksi_rifqi` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `users_rifqi`
--
ALTER TABLE `users_rifqi`
  MODIFY `id_user_rifqi` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `detail_resep_rifqi`
--
ALTER TABLE `detail_resep_rifqi`
  ADD CONSTRAINT `detail_resep_rifqi_ibfk_1` FOREIGN KEY (`id_resep_rifqi`) REFERENCES `resep_rifqi` (`id_resep_rifqi`),
  ADD CONSTRAINT `detail_resep_rifqi_ibfk_2` FOREIGN KEY (`id_obat_rifqi`) REFERENCES `obat_rifqi` (`id_obat_rifqi`);

--
-- Constraints for table `resep_rifqi`
--
ALTER TABLE `resep_rifqi`
  ADD CONSTRAINT `resep_rifqi_ibfk_1` FOREIGN KEY (`id_pasien_rifqi`) REFERENCES `pasien_rifqi` (`id_pasien_rifqi`),
  ADD CONSTRAINT `resep_rifqi_ibfk_2` FOREIGN KEY (`id_dokter_rifqi`) REFERENCES `dokter_rifqi` (`id_dokter_rifqi`);

--
-- Constraints for table `transaksi_rifqi`
--
ALTER TABLE `transaksi_rifqi`
  ADD CONSTRAINT `transaksi_rifqi_ibfk_1` FOREIGN KEY (`id_resep_rifqi`) REFERENCES `resep_rifqi` (`id_resep_rifqi`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
