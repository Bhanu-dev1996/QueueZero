import 'dart:io' show Platform;

import 'package:flutter/foundation.dart' show kIsWeb;

const defaultVenueSlug = 'clinic-kukatpally-01';

/// Override at run time: `flutter run --dart-define=API_BASE_URL=http://192.168.x.x:8000`
const _apiBaseFromEnv = String.fromEnvironment('API_BASE_URL');
const _receptionKeyFromEnv = String.fromEnvironment('RECEPTION_API_KEY');

/// Optional desk auth (must match API `RECEPTION_API_KEY`). Empty = dev mode.
String get receptionApiKey => _receptionKeyFromEnv;

String get apiBaseUrl {
  if (_apiBaseFromEnv.isNotEmpty) return _apiBaseFromEnv;
  if (kIsWeb) return 'http://127.0.0.1:8000';
  if (Platform.isAndroid) return 'http://10.0.2.2:8000';
  return 'http://127.0.0.1:8000';
}