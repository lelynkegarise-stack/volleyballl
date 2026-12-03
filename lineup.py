class Player:
    SKILL_TIERS = {
        "beginner": 10.0,
        "intermediate": 20.0,
        "advanced": 30.0
    }

    def __init__(self, name, grade, skill_level, serving_makes=0, serving_attempts=0, passing_makes=0, passing_attempts=0):
        self.name = name
        self.grade = grade
        self.skill_level = skill_level.strip().capitalize()

        self.serving_pct = (serving_makes / serving_attempts * 100.0) if serving_attempts > 0 else 0.0
        self.passing_pct = (passing_makes / passing_attempts * 100.0) if passing_attempts > 0 else 0.0

        tier_key = self.skill_level.lower()
        base_points = self.SKILL_TIERS.get(tier_key, 10.0)
        self.overall_score = base_points + (self.serving_pct * 0.1) + (self.passing_pct * 0.1)

    def __str__(self):
        stats_list = []
        if self.serving_pct > 0:
            stats_list.append(f"Serving: {self.serving_pct:.1f}%")
        if self.passing_pct > 0:
            stats_list.append(f"Passing: {self.passing_pct:.1f}%")

        stats_str = f" | {', '.join(stats_list)}" if stats_list else ""
        return f"{self.name} ({self.grade}) - Tier: {self.skill_level}{stats_str} [Score: {self.overall_score:.1f}]"


class VolleyballTeam:
    def __init__(self, team_name="My Team"):
        self.team_name = team_name
        self.players = []
        self.blocked_pairs = set()

    def add_player(self, name, grade, skill_level, serving_makes=0, serving_attempts=0, passing_makes=0, passing_attempts=0):
        player = Player(name, grade, skill_level, serving_makes, serving_attempts, passing_makes, passing_attempts)
        self.players.append(player)
        print(f"Added: {player.name}")

    def avoid_beside(self, player_a, player_b):
        """Prevent two players from being placed in adjacent positions."""
        pair = frozenset((player_a.strip().lower(), player_b.strip().lower()))
        self.blocked_pairs.add(pair)

    def _are_beside_blocked(self, player_a, player_b):
        if not player_a or not player_b:
            return False
        pair = frozenset((player_a.name.strip().lower(), player_b.name.strip().lower()))
        return pair in self.blocked_pairs

    def _is_high_tier(self, player):
        return player.skill_level in {"Advanced", "Intermediate"}

    def _pick_from_pool(self, pool, prev_player, allow_blocked=False):
        for idx, candidate in enumerate(pool):
            if allow_blocked or not self._are_beside_blocked(prev_player, candidate):
                return pool.pop(idx)
        return None

    def generate_lineup(self, starting_size=6):
        if len(self.players) < starting_size:
            print(f"\nWarning: You only have {len(self.players)} players on the roster, but need {starting_size} for a full lineup!")

        # Sort highest-to-lowest overall score so strongest players lead each group
        ranked = sorted(self.players, key=lambda p: p.overall_score, reverse=True)

        # High pool: strongest players (Advanced & top Intermediate)
        # Low pool: developing players (Beginners first, then remaining players)
        beginners_asc = sorted([p for p in self.players if p.skill_level == "Beginner"], key=lambda p: p.overall_score)
        non_beginners_desc = [p for p in ranked if p.skill_level != "Beginner"]

        high_pool = list(non_beginners_desc)
        low_pool = list(beginners_asc) + [p for p in ranked if p.skill_level == "Beginner" and p not in beginners_asc]

        starters = []
        # Start with a strong player so Position 1 sets the tone
        want_high = True

        while len(starters) < starting_size and (high_pool or low_pool):
            prev_player = starters[-1] if starters else None
            chosen = None

            # 1. Try preferred strength pool without violating blocked pairs
            primary_pool = high_pool if want_high else low_pool
            secondary_pool = low_pool if want_high else high_pool

            chosen = self._pick_from_pool(primary_pool, prev_player, allow_blocked=False)

            # 2. If preferred pool has no valid player, try the other pool without violating blocked pairs
            if chosen is None:
                chosen = self._pick_from_pool(secondary_pool, prev_player, allow_blocked=False)

            # 3. Last resort if all remaining players would hit a blocked pair
            if chosen is None:
                chosen = self._pick_from_pool(primary_pool, prev_player, allow_blocked=True) or self._pick_from_pool(secondary_pool, prev_player, allow_blocked=True)

            if chosen is None:
                break

            starters.append(chosen)
            # Remove chosen player from whichever pool still contains them
            if chosen in high_pool:
                high_pool.remove(chosen)
            if chosen in low_pool:
                low_pool.remove(chosen)

            # Alternate strength for the next adjacent spot
            want_high = not self._is_high_tier(chosen)

        placed_ids = {id(p) for p in starters}
        substitutes = [p for p in ranked if id(p) not in placed_ids]

        print(f"\n========================================")
        print(f"--- {self.team_name} Lineup ---")
        print(f"========================================")
        for i, player in enumerate(starters, start=1):
            print(f"Position {i}: {player}")

        if substitutes:
            print(f"\n--- Bench / Substitutes ---")
            for player in substitutes:
                print(f"- {player}")

        return starters, substitutes


if __name__ == "__main__":
    team = VolleyballTeam("Seahorses")

    team.add_player("Marlee", "3", "Beginner")
    team.add_player("Cora", "3", "Beginner", serving_makes=3, serving_attempts=5, passing_makes=1, passing_attempts=5)
    team.add_player("Olivia", "3", "Beginner", serving_makes=0, serving_attempts=5, passing_makes=0, passing_attempts=5)
    team.add_player("Zoe", "3", "Beginner", serving_makes=1, serving_attempts=5, passing_makes=0, passing_attempts=5)
    team.add_player("Katie", "4", "Intermediate", serving_makes=3, serving_attempts=5, passing_makes=3, passing_attempts=5)
    team.add_player("Riley", "4", "Advanced", serving_makes=5, serving_attempts=5, passing_makes=5, passing_attempts=5)
    team.add_player("Laikyn", "5", "Advanced", serving_makes=4, serving_attempts=5, passing_makes=3, passing_attempts=5)
    team.add_player("Emma", "5", "Intermediate", serving_makes=5, serving_attempts=5, passing_makes=4, passing_attempts=5)
    team.add_player("Mabry", "5", "Intermediate")
    team.add_player("Sawyer", "5", "Intermediate", serving_makes=3, serving_attempts=5, passing_makes=3, passing_attempts=5)
    # Example: keep two players from being placed right next to each other
    team.avoid_beside("Emma", "Zoe")
    team.avoid_beside("Emma", "Cora")
    team.avoid_beside("Cora", "Zoe")
    team.avoid_beside("Emma", "Laikyn")

    team.generate_lineup(starting_size=6)
