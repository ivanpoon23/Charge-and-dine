import heapq

from planner import STOP_MINUTES, reachable_chargers, usable_miles

MEAL_MINUTES = 40


def fastest_trip_with_meal(chargers, destination, miles_left, full_range, earliest, latest):
    """Return (minutes, stops, meal_stop), or None if no meal fits.

    The meal must start between earliest and latest, in minutes after leaving.
    """
    # minutes, position, miles_left, eaten, stops, meal
    queue = [(0, 0, miles_left, False, [], [])]
    visited = set()
    while queue:
        minutes, position, miles_left, eaten, stops, meal = heapq.heappop(queue)
        if position == destination and eaten:
            return minutes, stops, meal[0]
        if (position, miles_left, eaten) in visited:
            continue
        visited.add((position, miles_left, eaten))

        if eaten and position + usable_miles(miles_left) >= destination:
            arrival = minutes + destination - position
            heapq.heappush(queue, (arrival, destination, 0, eaten, stops, meal))
            continue

        for stop in reachable_chargers(chargers, position, miles_left):
            drive_time = stop.mile - position
            miles_on_arrival = miles_left - drive_time
            charged_to = max(miles_on_arrival, full_range * 0.8)
            charging_time = (charged_to - miles_on_arrival) / stop.miles_per_min + STOP_MINUTES
            arrival = minutes + drive_time
            charged_at = arrival + charging_time

            # Choice 1: just charge
            heapq.heappush(queue, (charged_at, stop.mile, charged_to, eaten, stops + [stop], meal))

            # Choice 2: charge and eat
            meal_start = max(arrival, earliest)  # wait if you're early
            if not eaten and meal_start <= latest:
                # your turn: set leave_at to whichever is later,
                leave_at = max(meal_start + MEAL_MINUTES, charged_at)
                # charged_at or the end of the meal
                heapq.heappush(queue, (leave_at, stop.mile, charged_to, True, stops + [stop], [stop]))
    return None