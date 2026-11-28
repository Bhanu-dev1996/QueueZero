import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../api/queue_api.dart';
import '../config.dart';
import '../models/queue_board.dart';
import '../providers/board_providers.dart';

class BoardScreen extends ConsumerWidget {
  const BoardScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final boardAsync = ref.watch(boardControllerProvider);
    final theme = Theme.of(context);
    const slug = defaultVenueSlug;

    return Scaffold(
      appBar: AppBar(
        title: const Text('QueueZero Desk'),
        actions: [
          IconButton(
            tooltip: 'Refresh',
            onPressed: () => ref.read(boardControllerProvider.notifier).refresh(),
            icon: const Icon(Icons.refresh),
          ),
        ],
      ),
      body: boardAsync.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => _ErrorBody(
          message: e.toString(),
          onRetry: () => ref.invalidate(boardControllerProvider),
        ),
        data: (board) => RefreshIndicator(
          onRefresh: () => ref.read(boardControllerProvider.notifier).refresh(),
          child: ListView(
            padding: const EdgeInsets.all(16),
            children: [
              Text(
                board.venueName,
                style: theme.textTheme.titleLarge?.copyWith(
                  fontWeight: FontWeight.w700,
                ),
              ),
              Text(
                'Venue: $slug · API: $apiBaseUrl',
                style: theme.textTheme.bodySmall,
              ),
              const SizedBox(height: 16),
              _ControlBar(
                hasServing: board.nowServing != null,
                onCallNext: () => _runAction(
                  context,
                  ref,
                  () => ref.read(boardControllerProvider.notifier).callNext(),
                ),
                onDone: () => _runAction(
                  context,
                  ref,
                  () => ref.read(boardControllerProvider.notifier).markDone(),
                ),
                onNoShow: () => _runAction(
                  context,
                  ref,
                  () => ref.read(boardControllerProvider.notifier).markNoShow(),
                ),
              ),
              const SizedBox(height: 20),
              _Section(
                title: 'Now serving',
                highlight: true,
                children: board.nowServing != null
                    ? [_TokenTile(token: board.nowServing!)]
                    : [const _EmptyHint('Tap Call next')],
              ),
              _Section(
                title: 'Next up (≤2 spots)',
                children: board.nextUp.isEmpty
                    ? [const _EmptyHint('None yet')]
                    : board.nextUp
                        .map((t) => _TokenTile(token: t))
                        .toList(),
              ),
              _Section(
                title: 'Waiting',
                children: board.waiting.isEmpty
                    ? [const _EmptyHint('Empty')]
                    : board.waiting
                        .map((t) => _TokenTile(token: t))
                        .toList(),
              ),
              _Section(
                title: 'On hold / no-show',
                children: board.onHold.isEmpty
                    ? [const _EmptyHint('None')]
                    : board.onHold
                        .map(
                          (t) => _TokenTile(
                            token: t,
                            trailing: TextButton(
                              onPressed: () => _runAction(
                                context,
                                ref,
                                () => ref
                                    .read(boardControllerProvider.notifier)
                                    .reinstate(t.id),
                              ),
                              child: const Text('Reinstate'),
                            ),
                          ),
                        )
                        .toList(),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Future<void> _runAction(
    BuildContext context,
    WidgetRef ref,
    Future<String?> Function() action,
  ) async {
    final messenger = ScaffoldMessenger.of(context);
    try {
      final undoLabel = await action();
      if (!context.mounted) return;
      if (undoLabel == null) return;
      messenger.showSnackBar(
        SnackBar(
          content: Text('$undoLabel — Undo'),
          duration: const Duration(seconds: 5),
          action: SnackBarAction(
            label: 'Undo',
            onPressed: () async {
              try {
                await ref.read(boardControllerProvider.notifier).undo();
              } on QueueApiException catch (e) {
                if (context.mounted) {
                  messenger.showSnackBar(
                    SnackBar(content: Text(e.message)),
                  );
                }
              }
            },
          ),
        ),
      );
    } on QueueApiException catch (e) {
      if (!context.mounted) return;
      await HapticFeedback.heavyImpact();
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(e.message),
          duration: const Duration(seconds: 4),
          backgroundColor: Colors.red.shade800,
        ),
      );
    }
  }
}

class _ControlBar extends StatelessWidget {
  const _ControlBar({
    required this.hasServing,
    required this.onCallNext,
    required this.onDone,
    required this.onNoShow,
  });

  final bool hasServing;
  final VoidCallback onCallNext;
  final VoidCallback onDone;
  final VoidCallback onNoShow;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        SizedBox(
          height: 64,
          child: FilledButton.icon(
            onPressed: onCallNext,
            icon: const Icon(Icons.campaign, size: 28),
            label: const Text('Call next', style: TextStyle(fontSize: 20)),
            style: FilledButton.styleFrom(
              backgroundColor: const Color(0xFF0F766E),
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(16),
              ),
            ),
          ),
        ),
        const SizedBox(height: 12),
        Row(
          children: [
            Expanded(
              child: OutlinedButton(
                onPressed: hasServing ? onDone : null,
                style: OutlinedButton.styleFrom(
                  minimumSize: const Size.fromHeight(52),
                  foregroundColor: Colors.green.shade900,
                ),
                child: const Text('Done', style: TextStyle(fontSize: 16)),
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: OutlinedButton(
                onPressed: hasServing ? onNoShow : null,
                style: OutlinedButton.styleFrom(
                  minimumSize: const Size.fromHeight(52),
                  foregroundColor: Colors.orange.shade900,
                ),
                child: const Text('No-show', style: TextStyle(fontSize: 16)),
              ),
            ),
          ],
        ),
      ],
    );
  }
}

class _Section extends StatelessWidget {
  const _Section({
    required this.title,
    required this.children,
    this.highlight = false,
  });

  final String title;
  final List<Widget> children;
  final bool highlight;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            title,
            style: TextStyle(
              fontSize: 14,
              fontWeight: FontWeight.w700,
              color: highlight ? const Color(0xFF0F766E) : Colors.grey.shade800,
            ),
          ),
          const SizedBox(height: 8),
          ...children,
        ],
      ),
    );
  }
}

class _TokenTile extends StatelessWidget {
  const _TokenTile({required this.token, this.trailing});

  final TokenSummary token;
  final Widget? trailing;

  @override
  Widget build(BuildContext context) {
    return Card(
      margin: const EdgeInsets.only(bottom: 8),
      child: ListTile(
        title: Text(
          token.displayCode,
          style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 18),
        ),
        subtitle: Text(token.customerName),
        trailing: trailing,
      ),
    );
  }
}

class _EmptyHint extends StatelessWidget {
  const _EmptyHint(this.text);

  final String text;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8),
      child: Text(text, style: TextStyle(color: Colors.grey.shade600)),
    );
  }
}

class _ErrorBody extends StatelessWidget {
  const _ErrorBody({required this.message, required this.onRetry});

  final String message;
  final VoidCallback onRetry;

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(message, textAlign: TextAlign.center),
            const SizedBox(height: 16),
            FilledButton(onPressed: onRetry, child: const Text('Retry')),
          ],
        ),
      ),
    );
  }
}