// test/widget_test.dart
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

// Import halaman utama aplikasi Anda
import 'package:klasifikasi_penyakit_padi/screen/login.dart';
// Atau jika ada splash screen / main page
// import 'package:klasifikasi_penyakit_padi/screen/homepage.dart';

void main() {
  testWidgets('Login page smoke test', (WidgetTester tester) async {
    // Build our app with LoginPage
    await tester.pumpWidget(
      const MaterialApp(
        home: LoginPage(),
      ),
    );

    // Verify that login page elements exist
    expect(find.text('PadiDetect'), findsOneWidget);
    expect(find.byType(TextField), findsWidgets);
    expect(find.text('Login'), findsOneWidget);
  });

  testWidgets('App has title', (WidgetTester tester) async {
    // Build our app
    await tester.pumpWidget(
      const MaterialApp(
        home: LoginPage(),
      ),
    );

    // Verify app title
    expect(find.text('PadiDetect'), findsOneWidget);
  });
}
