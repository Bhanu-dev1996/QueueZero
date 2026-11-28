import 'package:flutter/material.dart';

void main() {
  runApp(const QueueZeroReceptionistApp());
}

class QueueZeroReceptionistApp extends StatelessWidget {
  const QueueZeroReceptionistApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'QueueZero Receptionist',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFF0F766E),
          brightness: Brightness.light,
        ),
        useMaterial3: true,
      ),
      home: const SetupPlaceholderScreen(),
    );
  }
}

class SetupPlaceholderScreen extends StatelessWidget {
  const SetupPlaceholderScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('QueueZero'),
        centerTitle: true,
      ),
      body: const Padding(
        padding: EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Receptionist controller',
              style: TextStyle(fontSize: 22, fontWeight: FontWeight.w600),
            ),
            SizedBox(height: 12),
            Text(
              'Setup complete. Live board and queue controls will be added in the implementation phase.',
            ),
          ],
        ),
      ),
    );
  }
}