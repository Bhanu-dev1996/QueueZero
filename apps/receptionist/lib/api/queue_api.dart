import 'dart:convert';

import 'package:http/http.dart' as http;

import '../config.dart';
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

  Uri _uri(String path) => Uri.parse('$baseUrl$path');

  Future<QueueBoardState> fetchBoard(String slug) async {
    final res = await _client.get(_uri('/venues/$slug/board'));
    return _parseBoard(res);
  }

  Future<QueueBoardState> callNext(String slug) async {
    final res = await _client.post(_uri('/venues/$slug/actions/call-next'));
    return _parseBoard(res);
  }

  Future<QueueBoardState> markDone(String slug) async {
    final res = await _client.post(_uri('/venues/$slug/actions/done'));
    return _parseBoard(res);
  }

  Future<QueueBoardState> markNoShow(String slug) async {
    final res = await _client.post(_uri('/venues/$slug/actions/no-show'));
    return _parseBoard(res);
  }

  Future<QueueBoardState> reinstate(String slug, String tokenId) async {
    final res = await _client.post(
      _uri('/venues/$slug/actions/reinstate/$tokenId'),
    );
    return _parseBoard(res);
  }

  QueueBoardState _parseBoard(http.Response res) {
    final body = jsonDecode(res.body);
    if (res.statusCode >= 200 && res.statusCode < 300) {
      return QueueBoardState.fromJson(body as Map<String, dynamic>);
    }
    final detail = body is Map && body['detail'] != null
        ? body['detail'].toString()
        : 'Request failed (${res.statusCode})';
    throw QueueApiException(detail, statusCode: res.statusCode);
  }

  /// SSE URL for live board updates.
  Uri boardStreamUri(String slug) => _uri('/venues/$slug/stream');
}