import 'queue_board.dart';

class QueueActionResult {
  QueueActionResult({required this.board, this.undoLabel});

  final QueueBoardState board;
  final String? undoLabel;

  factory QueueActionResult.fromJson(Map<String, dynamic> json) {
    final undo = json['undo'] as Map<String, dynamic>?;
    return QueueActionResult(
      board: QueueBoardState.fromJson(json['board'] as Map<String, dynamic>),
      undoLabel: undo?['label'] as String?,
    );
  }
}