import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'screens/board_screen.dart';

void main() {
  runApp(const ProviderScope(child: QueueZeroReceptionistApp()));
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
      home: const BoardScreen(),
    );
  }
}