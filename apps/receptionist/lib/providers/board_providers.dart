import 'dart:async';
import 'dart:convert';

import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../api/queue_api.dart';
import '../config.dart';
import '../models/queue_action_result.dart';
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
      await _sse!.connect(
        _api.boardStreamUri(_slug),
        (event, data) {
        if (event == 'queue_state') {
          try {
            final board = QueueBoardState.fromJson(
              jsonDecode(data) as Map<String, dynamic>,
            );
            state = AsyncValue.data(board);
          } catch (_) {}
        }
        },
        headers: _api.streamHeaders,
      );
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

  Future<String?> callNext() async {
    return _act(() => _api.callNext(_slug), haptic: true);
  }

  Future<String?> markDone() async {
    return _act(() => _api.markDone(_slug));
  }

  Future<String?> markNoShow() async {
    return _act(() => _api.markNoShow(_slug));
  }

  Future<String?> recall() async {
    final previous = state.value;
    try {
      await HapticFeedback.heavyImpact();
      final result = await _api.recall(_slug);
      state = AsyncValue.data(result.board);
      final code = result.board.nowServing?.displayCode;
      return code != null ? 'Recall sent for $code' : 'Recall sent';
    } on QueueApiException {
      if (previous != null) state = AsyncValue.data(previous);
      rethrow;
    }
  }

  Future<String?> reinstate(String tokenId) async {
    return _act(() => _api.reinstate(_slug, tokenId));
  }

  Future<void> undo() async {
    final board = await _api.undo(_slug);
    state = AsyncValue.data(board);
  }

  Future<String?> _act(
    Future<dynamic> Function() fn, {
    bool haptic = false,
  }) async {
    final previous = state.value;
    try {
      if (haptic) await HapticFeedback.mediumImpact();
      final result = await fn();
      if (result is QueueActionResult) {
        state = AsyncValue.data(result.board);
        return result.undoLabel;
      }
      return null;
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