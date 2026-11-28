import 'dart:async';
import 'dart:convert';

import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../api/queue_api.dart';
import '../config.dart';
import '../models/queue_board.dart';
import '../services/sse_client.dart';

final queueApiProvider = Provider<QueueApi>((ref) {
  final api = QueueApi();
  ref.onDispose(api.dispose);
  return api;
});

class BoardController extends Notifier<AsyncValue<QueueBoardState>> {
  SseClient? _sse;
  StreamSubscription<void>? _reconnectTimer;

  @override
  AsyncValue<QueueBoardState> build() {
    ref.onDispose(_dispose);
    Future.microtask(_bootstrap);
    return const AsyncValue.loading();
  }

  QueueApi get _api => ref.read(queueApiProvider);
  String get _slug => defaultVenueSlug;

  Future<void> _bootstrap() async {
    try {
      final board = await _api.fetchBoard(_slug);
      state = AsyncValue.data(board);
      await _startSse();
    } catch (e, st) {
      state = AsyncValue.error(e, st);
    }
  }

  Future<void> refresh() async {
    try {
      final board = await _api.fetchBoard(_slug);
      state = AsyncValue.data(board);
    } catch (e, st) {
      state = AsyncValue.error(e, st);
    }
  }

  Future<void> _startSse() async {
    _sse ??= SseClient(_api.client);
    try {
      await _sse!.connect(_api.boardStreamUri(_slug), (event, data) {
        if (event == 'queue_state') {
          try {
            final board = QueueBoardState.fromJson(
              jsonDecode(data) as Map<String, dynamic>,
            );
            state = AsyncValue.data(board);
          } catch (_) {}
        }
      });
    } catch (_) {
      _scheduleReconnect();
    }
  }

  void _scheduleReconnect() {
    _reconnectTimer?.cancel();
    _reconnectTimer = Stream<void>.periodic(const Duration(seconds: 3))
        .take(1)
        .listen((_) => _startSse());
  }

  Future<void> _dispose() async {
    _reconnectTimer?.cancel();
    await _sse?.disconnect();
  }

  Future<void> callNext() async {
    await _act(() => _api.callNext(_slug), haptic: true);
  }

  Future<void> markDone() async {
    await _act(() => _api.markDone(_slug));
  }

  Future<void> markNoShow() async {
    await _act(() => _api.markNoShow(_slug));
  }

  Future<void> reinstate(String tokenId) async {
    await _act(() => _api.reinstate(_slug, tokenId));
  }

  Future<void> _act(
    Future<QueueBoardState> Function() fn, {
    bool haptic = false,
  }) async {
    final previous = state.value;
    try {
      if (haptic) await HapticFeedback.mediumImpact();
      final board = await fn();
      state = AsyncValue.data(board);
    } on QueueApiException {
      if (previous != null) state = AsyncValue.data(previous);
      rethrow;
    }
  }
}

final boardControllerProvider =
    NotifierProvider<BoardController, AsyncValue<QueueBoardState>>(
  BoardController.new,
);