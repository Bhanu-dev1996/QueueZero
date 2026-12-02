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
          child: LayoutBuilder(
            builder: (context, constraints) {
              final wide = constraints.maxWidth >= 720;
              final header = [
                Text(
                  board.venueName,
                  style: theme.textTheme.titleLarge?.copyWith(
                    fontWeight: FontWeight.w700,
                    fontSize: wide ? 28 : null,
                  ),
                ),
                Text(
                  'Venue: $slug · API: $apiBaseUrl',
                  style: theme.textTheme.bodySmall,
                ),
                const SizedBox(height: 16),
                _ControlBar(
                  wide: wide,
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
                  onRecall: board.nowServing != null
                      ? () => _runRecall(context, ref)
                      : null,
                ),
              ];

              final sections = [
                _Section(
                  title: 'Now serving',
                  highlight: true,
                  children: board.nowServing != null
                      ? [_TokenTile(token: board.nowServing!, large: wide)]
                      : [const _EmptyHint('Tap Call next')],
                ),
                _Section(
                  title: 'Next up (≤2 spots)',
                  children: board.nextUp.isEmpty
                      ? [const _EmptyHint('None yet')]
                      : board.nextUp.map((t) => _TokenTile(token: t)).toList(),
                ),
                _Section(
                  title: 'Waiting',
                  children: board.waiting.isEmpty
                      ? [const _EmptyHint('Empty')]
                      : board.waiting.map((t) => _TokenTile(token: t)).toList(),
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
              ];

              if (!wide) {
                return ListView(
                  padding: const EdgeInsets.all(16),
                  children: [...header, const SizedBox(height: 20), ...sections],
                );
              }

              return ListView(
                padding: const EdgeInsets.all(24),
                children: [
                  ...header,
                  const SizedBox(height: 24),
                  Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Expanded(flex: 2, child: Column(children: [sections.first])),
                      const SizedBox(width: 24),
                      Expanded(flex: 3, child: Column(children: sections.sublist(1))),
                    ],
                  ),
                ],
              );
            },
          ),
        ),
      ),
    );
  }

  Future<void> _runRecall(BuildContext context, WidgetRef ref) async {
    final messenger = ScaffoldMessenger.of(context);
    try {
      final msg = await ref.read(boardControllerProvider.notifier).recall();
      if (!context.mounted || msg == null) return;
      messenger.showSnackBar(SnackBar(content: Text(msg)));
    } on QueueApiException catch (e) {
      if (!context.mounted) return;
      messenger.showSnackBar(SnackBar(content: Text(e.message)));
    }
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
      if (!context.mounted) return;
      messenger.showSnackBar(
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
    required this.wide,
    required this.hasServing,
    required this.onCallNext,
    required this.onDone,
    required this.onNoShow,
    this.onRecall,
  });

  final bool wide;
  final bool hasServing;
  final VoidCallback onCallNext;
  final VoidCallback onDone;
  final VoidCallback onNoShow;
  final VoidCallback? onRecall;

  @override
  Widget build(BuildContext context) {
    final callHeight = wide ? 72.0 : 64.0;
    final fontSize = wide ? 22.0 : 20.0;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        SizedBox(
          height: callHeight,
          child: FilledButton.icon(
            onPressed: onCallNext,
            icon: Icon(Icons.campaign, size: wide ? 32 : 28),
            label: Text('Call next', style: TextStyle(fontSize: fontSize)),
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
                  minimumSize: Size.fromHeight(wide ? 56 : 52),
                  foregroundColor: Colors.green.shade900,
                ),
                child: Text('Done', style: TextStyle(fontSize: wide ? 18 : 16)),
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: OutlinedButton(
                onPressed: hasServing ? onNoShow : null,
                style: OutlinedButton.styleFrom(
                  minimumSize: Size.fromHeight(wide ? 56 : 52),
                  foregroundColor: Colors.orange.shade900,
                ),
                child: Text('No-show', style: TextStyle(fontSize: wide ? 18 : 16)),
              ),
            ),
          ],
        ),
        if (onRecall != null) ...[
          const SizedBox(height: 12),
          OutlinedButton.icon(
            onPressed: onRecall,
            icon: const Icon(Icons.notifications_active_outlined),
            label: const Text('Recall / ring current'),
            style: OutlinedButton.styleFrom(
              minimumSize: Size.fromHeight(wide ? 52 : 48),
            ),
          ),
        ],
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
  const _TokenTile({required this.token, this.trailing, this.large = false});

  final TokenSummary token;
  final Widget? trailing;
  final bool large;

  @override
  Widget build(BuildContext context) {
    return Card(
      margin: const EdgeInsets.only(bottom: 8),
      child: ListTile(
        title: Text(
          token.displayCode,
          style: TextStyle(
            fontWeight: FontWeight.w700,
            fontSize: large ? 26 : 18,
          ),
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