import 'dart:convert';

import 'package:http/http.dart' as http;

import '../config.dart';
import '../models/queue_action_result.dart';
import '../models/queue_board.dart';

class QueueApiException implements Exception {
  QueueApiException(this.message, {this.statusCode});

  final String message;
  final int? statusCode;

  @override
  String toString() => message;
}

class QueueApi {
  QueueApi({http.Client? client}) : _client = client ?? http.Client();

  final http.Client _client;
  final String baseUrl = apiBaseUrl;

  http.Client get client => _client;

  void dispose() => _client.close();

  Map<String, String> get _authHeaders {
    if (receptionApiKey.isEmpty) return {};
    return {'X-Reception-Key': receptionApiKey};
  }

  Uri _uri(String path) => Uri.parse('$baseUrl$path');

  Future<QueueBoardState> fetchBoard(String slug) async {
    final res = await _client.get(_uri('/venues/$slug/board'), headers: _authHeaders);
    return _parseBoard(res);
  }

  Future<QueueActionResult> callNext(String slug) async {
    final res = await _client.post(
      _uri('/venues/$slug/actions/call-next'),
      headers: _authHeaders,
    );
    return _parseAction(res);
  }

  Future<QueueActionResult> markDone(String slug) async {
    final res = await _client.post(
      _uri('/venues/$slug/actions/done'),
      headers: _authHeaders,
    );
    return _parseAction(res);
  }

  Future<QueueActionResult> recall(String slug) async {
    final res = await _client.post(
      _uri('/venues/$slug/actions/recall'),
      headers: _authHeaders,
    );
    return _parseAction(res);
  }

  Future<QueueActionResult> markNoShow(String slug) async {
    final res = await _client.post(
      _uri('/venues/$slug/actions/no-show'),
      headers: _authHeaders,
    );
    return _parseAction(res);
  }

  Future<QueueActionResult> reinstate(String slug, String tokenId) async {
    final res = await _client.post(
      _uri('/venues/$slug/actions/reinstate/$tokenId'),
      headers: _authHeaders,
    );
    return _parseAction(res);
  }

  Future<QueueBoardState> undo(String slug) async {
    final res = await _client.post(
      _uri('/venues/$slug/actions/undo'),
      headers: _authHeaders,
    );
    return _parseBoard(res);
  }

  QueueBoardState _parseBoard(http.Response res) {
    final body = jsonDecode(res.body);
    if (res.statusCode >= 200 && res.statusCode < 300) {
      final map = body as Map<String, dynamic>;
      if (map.containsKey('board')) {
        return QueueBoardState.fromJson(map['board'] as Map<String, dynamic>);
      }
      return QueueBoardState.fromJson(map);
    }
    final detail = body is Map && body['detail'] != null
        ? body['detail'].toString()
        : 'Request failed (${res.statusCode})';
    throw QueueApiException(detail, statusCode: res.statusCode);
  }

  QueueActionResult _parseAction(http.Response res) {
    final body = jsonDecode(res.body);
    if (res.statusCode >= 200 && res.statusCode < 300) {
      return QueueActionResult.fromJson(body as Map<String, dynamic>);
    }
    final detail = body is Map && body['detail'] != null
        ? body['detail'].toString()
        : 'Request failed (${res.statusCode})';
    throw QueueApiException(detail, statusCode: res.statusCode);
  }

  Uri boardStreamUri(String slug) => _uri('/venues/$slug/stream');

  Map<String, String> get streamHeaders => _authHeaders;
}