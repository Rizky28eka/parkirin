"""Keputusan awal atas hasil pembacaan pelat: lanjut otomatis atau ke antrean koreksi petugas."""

from dataclasses import dataclass

DEFAULT_THRESHOLD = 0.85


@dataclass(frozen=True)
class PlateReading:
    text: str
    char_confidences: tuple[float, ...]

    @property
    def confidence(self) -> float:
        """Keyakinan keseluruhan = keyakinan karakter terendah, agar satu karakter ragu menahan palang."""
        return min(self.char_confidences) if self.char_confidences else 0.0


def needs_attendant(reading: PlateReading, threshold: float = DEFAULT_THRESHOLD) -> bool:
    """Palang tidak boleh terbuka otomatis bila pembacaan kosong atau di bawah ambang."""
    if not reading.text:
        return True
    return reading.confidence < threshold
