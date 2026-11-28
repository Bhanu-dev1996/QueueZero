class TokenSummary {
  TokenSummary({
    required this.id,
    required this.displayCode,
    required this.status,
    required this.customerName,
    required this.tokenNumber,
  });

  final String id;
  final String displayCode;
  final String status;
  final String customerName;
  final int tokenNumber;

  factory TokenSummary.fromJson(Map<String, dynamic> json) {
    return TokenSummary(
      id: json['id'] as String,
      displayCode: json['display_code'] as String,
      status: json['status'] as String,
      customerName: json['customer_name'] as String,
      tokenNumber: json['token_number'] as int,
    );
  }
}

class QueueBoardState {
  QueueBoardState({
    required this.venueSlug,
    required this.venueName,
    required this.counterId,
    this.nowServing,
    required this.nextUp,
    required this.waiting,
    required this.onHold,
    required this.currentServingNumber,
    required this.averageServiceMinutes,
  });

  final String venueSlug;
  final String venueName;
  final String counterId;
  final TokenSummary? nowServing;
  final List<TokenSummary> nextUp;
  final List<TokenSummary> waiting;
  final List<TokenSummary> onHold;
  final int currentServingNumber;
  final int averageServiceMinutes;

  factory QueueBoardState.fromJson(Map<String, dynamic> json) {
    return QueueBoardState(
      venueSlug: json['venue_slug'] as String,
      venueName: json['venue_name'] as String,
      counterId: json['counter_id'] as String,
      nowServing: json['now_serving'] != null
          ? TokenSummary.fromJson(json['now_serving'] as Map<String, dynamic>)
          : null,
      nextUp: (json['next_up'] as List<dynamic>)
          .map((e) => TokenSummary.fromJson(e as Map<String, dynamic>))
          .toList(),
      waiting: (json['waiting'] as List<dynamic>)
          .map((e) => TokenSummary.fromJson(e as Map<String, dynamic>))
          .toList(),
      onHold: (json['on_hold'] as List<dynamic>)
          .map((e) => TokenSummary.fromJson(e as Map<String, dynamic>))
          .toList(),
      currentServingNumber: json['current_serving_number'] as int,
      averageServiceMinutes: json['average_service_minutes'] as int,
    );
  }
}