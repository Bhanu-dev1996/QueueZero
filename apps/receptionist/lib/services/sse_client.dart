import 'dart:async';
import 'dart:convert';

import 'package:http/http.dart' as http;

typedef SseEventHandler = void Function(String event, String data);

/// Minimal SSE client for FastAPI `text/event-stream` responses.
class SseClient {
  SseClient(this._client);

  final http.Client _client;
  StreamSubscription<List<int>>? _subscription;
  String _buffer = '';

  Future<void> connect(
    Uri url,
    SseEventHandler onEvent, {
    Map<String, String> headers = const {},
  }) async {
    await disconnect();
    final request = http.Request('GET', url);
    request.headers['Accept'] = 'text/event-stream';
    request.headers.addAll(headers);
    final response = await _client.send(request);
    if (response.statusCode != 200) {
      throw HttpException('SSE failed: ${response.statusCode}');
    }

    _subscription = response.stream.listen(
      (chunk) {
        _buffer += utf8.decode(chunk);
        _flushEvents(onEvent);
      },
      onError: (_) {},
      cancelOnError: true,
    );
  }

  void _flushEvents(SseEventHandler onEvent) {
    while (_buffer.contains('\n\n')) {
      final idx = _buffer.indexOf('\n\n');
      final block = _buffer.substring(0, idx);
      _buffer = _buffer.substring(idx + 2);
      var eventName = 'message';
      final dataLines = <String>[];
      for (final line in block.split('\n')) {
        if (line.startsWith('event:')) {
          eventName = line.substring(6).trim();
        } else if (line.startsWith('data:')) {
          dataLines.add(line.substring(5).trim());
        }
      }
      if (dataLines.isNotEmpty) {
        onEvent(eventName, dataLines.join('\n'));
      }
    }
  }

  Future<void> disconnect() async {
    await _subscription?.cancel();
    _subscription = null;
    _buffer = '';
  }
}

class HttpException implements Exception {
  HttpException(this.message);
  final String message;
}