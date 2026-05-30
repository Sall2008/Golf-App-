from dataclasses import dataclass


@dataclass(frozen=True)
class HoleLayout:
    number: int
    par: int
    tee: tuple[float, float]
    green: tuple[float, float]
    dogleg: tuple[float, float] | None = None

    @property
    def path(self) -> list[tuple[float, float]]:
        if self.dogleg is None:
            return [self.tee, self.green]
        return [self.tee, self.dogleg, self.green]

    @property
    def label_position(self) -> tuple[float, float]:
        return self.dogleg or self.green


# Schematic first-pass layout for the Bochumer Golfclub.
# The official website provides hole numbers and pars, but not GPS coordinates.
# Keep these coordinates easy to adjust once exact tee/green points are available.
BOCHUMER_GOLFCLUB_HOLES: list[HoleLayout] = [
    HoleLayout(1, 5, (51.42910, 7.25660), (51.42795, 7.25185), (51.42860, 7.25425)),
    HoleLayout(2, 4, (51.42790, 7.25180), (51.43010, 7.24980), (51.42895, 7.25060)),
    HoleLayout(3, 3, (51.43015, 7.25005), (51.43110, 7.25185)),
    HoleLayout(4, 5, (51.43110, 7.25210), (51.43320, 7.25735), (51.43210, 7.25495)),
    HoleLayout(5, 4, (51.43310, 7.25755), (51.43155, 7.26160), (51.43225, 7.25980)),
    HoleLayout(6, 5, (51.43135, 7.26155), (51.42885, 7.26600), (51.43020, 7.26380)),
    HoleLayout(7, 4, (51.42875, 7.26580), (51.42670, 7.26310), (51.42770, 7.26455)),
    HoleLayout(8, 4, (51.42665, 7.26300), (51.42470, 7.26025), (51.42555, 7.26135)),
    HoleLayout(9, 3, (51.42485, 7.26020), (51.42625, 7.25830)),
    HoleLayout(10, 4, (51.42875, 7.25850), (51.42685, 7.25525), (51.42780, 7.25675)),
    HoleLayout(11, 3, (51.42695, 7.25500), (51.42575, 7.25355)),
    HoleLayout(12, 4, (51.42570, 7.25340), (51.42370, 7.25580), (51.42455, 7.25475)),
    HoleLayout(13, 5, (51.42375, 7.25600), (51.42435, 7.26355), (51.42395, 7.25985)),
    HoleLayout(14, 3, (51.42455, 7.26355), (51.42605, 7.26485)),
    HoleLayout(15, 4, (51.42615, 7.26485), (51.42850, 7.26230), (51.42715, 7.26365)),
    HoleLayout(16, 4, (51.42855, 7.26215), (51.43070, 7.25910), (51.42960, 7.26080)),
    HoleLayout(17, 3, (51.43080, 7.25895), (51.43165, 7.25710)),
    HoleLayout(18, 5, (51.43170, 7.25700), (51.42895, 7.25845), (51.43030, 7.25785)),
]
