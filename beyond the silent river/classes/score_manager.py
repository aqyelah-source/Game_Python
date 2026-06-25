# Handles scoring, time bonus calculation, and score history per level

from utils.constants import (
    SCORE_BASE, SCORE_PER_MOVE,
    SCORE_TIME_BONUS_50, SCORE_TIME_BONUS_25,
    LEVEL_CONFIG,
)


class LevelScore:
    """
    Stores the result of a single completed level.

    Attributes:
        level_num  (int)  : Which level (1, 2, 3)
        moves      (int)  : How many crossings were made
        time_taken (float): Seconds elapsed
        time_limit (float): Total allowed seconds
        base_score (int)  : Score before time bonus
        time_bonus (int)  : Bonus based on remaining time
        total      (int)  : Final level score (min 0)
    """

    def __init__(self, level_num: int, moves: int,
                 time_taken: float, time_limit: float):
        self.level_num  = level_num
        self.moves      = moves
        self.time_taken = round(time_taken, 1)
        self.time_limit = time_limit
        self.base_score = max(0, SCORE_BASE - moves * SCORE_PER_MOVE)
        self.time_bonus = self._calc_bonus(time_taken, time_limit)
        self.total      = self.base_score + self.time_bonus

    def _calc_bonus(self, taken: float, limit: float) -> int:
        remaining = limit - taken
        pct       = remaining / limit if limit > 0 else 0
        if pct > 0.50:
            return SCORE_TIME_BONUS_50
        elif pct > 0.25:
            return SCORE_TIME_BONUS_25
        return 0

    @property
    def time_remaining(self) -> float:
        return max(0.0, self.time_limit - self.time_taken)

    @property
    def time_remaining_pct(self) -> float:
        return self.time_remaining / self.time_limit if self.time_limit > 0 else 0

    def summary(self, lang: str = "en") -> list[str]:
        """Score breakdown lines for win screen."""
        if lang == "bm":
            return [
                f"Gerakan  :  {self.moves}  ×  -{SCORE_PER_MOVE}",
                f"Markah Asas   :  {self.base_score}",
                f"Bonus Masa    :  +{self.time_bonus}",
                f"{'─'*26}",
                f"Jumlah Tahap  :  {self.total}",
            ]
        return [
            f"Moves     :  {self.moves}  ×  -{SCORE_PER_MOVE}",
            f"Base Score    :  {self.base_score}",
            f"Time Bonus    :  +{self.time_bonus}",
            f"{'─'*26}",
            f"Level Total   :  {self.total}",
        ]

    def __repr__(self):
        return (f"<LevelScore L{self.level_num} "
                f"moves={self.moves} bonus={self.time_bonus} total={self.total}>")


class ScoreManager:
    """
    Tracks scores across all levels in one playthrough.

    Usage:
        sm = ScoreManager()
        ls = sm.record_level(1, moves=5, time_taken=18.0, time_limit=30.0)
        print(sm.total_score)
    """

    def __init__(self):
        self.level_scores: list[LevelScore] = []

    #Recording

    def record_level(self, level_num: int, moves: int,
                     time_taken: float, time_limit: float) -> LevelScore:
        ls = LevelScore(level_num, moves, time_taken, time_limit)
        self.level_scores.append(ls)
        return ls

    #Queries

    @property
    def total_score(self) -> int:
        return sum(ls.total for ls in self.level_scores)

    @property
    def levels_completed(self) -> int:
        return len(self.level_scores)

    @property
    def total_moves(self) -> int:
        return sum(ls.moves for ls in self.level_scores)

    def get_level_score(self, level_num: int) -> LevelScore | None:
        for ls in self.level_scores:
            if ls.level_num == level_num:
                return ls
        return None

    #Rank

    def rank(self) -> str:
        t = self.total_score
        if t >= 300:    return "S"
        elif t >= 250:  return "A"
        elif t >= 200:  return "B"
        elif t >= 150:  return "C"
        else:           return "D"

    def rank_label(self, lang: str = "en") -> str:
        labels = {
            "S": {"en": "Legendary Tok Pawang!",      "bm": "Tok Pawang Lagenda!"},
            "A": {"en": "Master of the Silent River!", "bm": "Pakar Sungai Senyap!"},
            "B": {"en": "Skilled Ferryman!",           "bm": "Jurumudi Mahir!"},
            "C": {"en": "Apprentice Ferryman",         "bm": "Jurumudi Pelatih"},
            "D": {"en": "The river claims the lost…",  "bm": "Sungai menuntut yang sesat…"},
        }
        return labels.get(self.rank(), {}).get(lang, "")

    def rank_color(self) -> tuple:
        colors = {
            "S": (255, 220,   0),
            "A": (180, 255, 120),
            "B": (120, 200, 255),
            "C": (255, 255, 255),
            "D": (160, 160, 160),
        }
        return colors.get(self.rank(), (255, 255, 255))

    #Final summary

    def final_summary(self, lang: str = "en") -> list[str]:
        """Full score breakdown for final score screen."""
        lines = []
        for ls in self.level_scores:
            cfg      = LEVEL_CONFIG[ls.level_num]
            name_key = "name_bm" if lang == "bm" else "name_en"
            lines.append(f"  {cfg[name_key]}")
            if lang == "bm":
                lines.append(
                    f"    Gerakan: {ls.moves}  |  "
                    f"Bonus: +{ls.time_bonus}  |  "
                    f"Markah: {ls.total}"
                )
            else:
                lines.append(
                    f"    Moves: {ls.moves}  |  "
                    f"Bonus: +{ls.time_bonus}  |  "
                    f"Score: {ls.total}"
                )
            lines.append("")

        lines.append("═" * 34)
        if lang == "bm":
            lines.append(f"  JUMLAH MARKAH  :  {self.total_score}")
        else:
            lines.append(f"  TOTAL SCORE    :  {self.total_score}")

        return lines

    #Reset

    def reset(self):
        self.level_scores.clear()

    def __repr__(self):
        return (f"<ScoreManager levels={self.levels_completed} "
                f"total={self.total_score} rank={self.rank()}>")