"""Dummy instruction-manual content for the AeroBrew 3000 coffee maker.

Each section represents a "page" of a fictional product manual and is the unit
that the search engines operate over. Real content would come from a parser
that ingests PDFs / HTML / Markdown manuals.
"""

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class Section:
    """A single page / section of the instruction manual."""

    page: int
    anchor: str           # used to build a deep link like manual://#anchor
    title: str
    body: str

    @property
    def link(self) -> str:
        return f"manual://page-{self.page}#{self.anchor}"


MANUAL_TITLE = "AeroBrew 3000 — Owner's Manual"


SECTIONS: List[Section] = [
    Section(
        page=1,
        anchor="welcome",
        title="Welcome to the AeroBrew 3000",
        body=(
            "Thank you for purchasing the AeroBrew 3000 espresso machine. "
            "This manual will guide you through unboxing, setup, daily use, "
            "cleaning, and troubleshooting. Please read it fully before "
            "operating the appliance for the first time. The AeroBrew 3000 "
            "is designed for indoor household use only."
        ),
    ),
    Section(
        page=2,
        anchor="safety",
        title="Important Safety Information",
        body=(
            "Always plug the machine directly into a grounded wall outlet. "
            "Do not immerse the base, power cord, or plug in water. Keep the "
            "machine out of reach of children. The steam wand and brew head "
            "become extremely hot during operation; allow ten minutes to "
            "cool down before cleaning. If the power cord is damaged, stop "
            "use immediately and contact customer support."
        ),
    ),
    Section(
        page=3,
        anchor="unboxing",
        title="Unboxing and First-Time Setup",
        body=(
            "Carefully remove the AeroBrew 3000 from the box along with the "
            "portafilter, single and double shot baskets, tamper, water "
            "reservoir, and drip tray. Rinse the water reservoir with cold "
            "tap water and fill it to the MAX line. Insert the reservoir at "
            "the rear of the machine until it clicks. Plug in the power "
            "cord and press the power button."
        ),
    ),
    Section(
        page=4,
        anchor="first-brew",
        title="Pulling Your First Espresso Shot",
        body=(
            "Allow the machine to preheat for three minutes. Grind 18 grams "
            "of fresh coffee beans on a fine espresso setting. Distribute "
            "the grounds evenly in the double basket and tamp firmly with "
            "about 15 kilograms of pressure. Lock the portafilter into the "
            "brew head and press the double shot button. A proper shot "
            "should pour for 25 to 30 seconds and yield roughly 36 grams "
            "of espresso."
        ),
    ),
    Section(
        page=5,
        anchor="milk-steaming",
        title="Steaming and Frothing Milk",
        body=(
            "Fill a stainless steel pitcher one third full with cold whole "
            "milk. Purge the steam wand for two seconds to clear condensed "
            "water. Submerge the tip of the wand just below the surface of "
            "the milk and turn the steam knob fully open. Stretch the milk "
            "for the first few seconds, then submerge the wand deeper to "
            "create a smooth whirlpool. Stop steaming at 60 degrees Celsius "
            "for the best microfoam latte art."
        ),
    ),
    Section(
        page=6,
        anchor="descaling",
        title="Descaling the Boiler",
        body=(
            "Hard water minerals will accumulate in the boiler over time "
            "and reduce performance. Descale the AeroBrew 3000 every two "
            "months, or whenever the orange descale indicator light turns "
            "on. Mix one packet of citric acid descaler with one liter of "
            "warm water and pour into the reservoir. Hold the power and "
            "steam buttons together for five seconds to enter descale mode. "
            "The cycle takes approximately 20 minutes."
        ),
    ),
    Section(
        page=7,
        anchor="cleaning",
        title="Daily Cleaning and Maintenance",
        body=(
            "After each use, wipe the steam wand with a damp cloth and "
            "purge it for two seconds. Knock spent coffee pucks into the "
            "knock box and rinse the portafilter under running water. Once "
            "a week, backflush the brew group using the blind basket and a "
            "half teaspoon of espresso machine detergent. Empty and rinse "
            "the drip tray daily to prevent odors."
        ),
    ),
    Section(
        page=8,
        anchor="troubleshooting-no-power",
        title="Troubleshooting: Machine Will Not Turn On",
        body=(
            "If the AeroBrew 3000 does not power on, first confirm that "
            "the outlet is live by plugging in another appliance. Inspect "
            "the power cord for visible damage. Check that the water "
            "reservoir is fully seated; a safety interlock prevents power "
            "when the reservoir is missing. If the unit still does not "
            "respond, the internal thermal fuse may have tripped and the "
            "machine must be serviced."
        ),
    ),
    Section(
        page=9,
        anchor="troubleshooting-leaks",
        title="Troubleshooting: Water Leaks From the Portafilter",
        body=(
            "Water dripping from the edges of the portafilter during a "
            "brew usually means the puck is too coarse or under-dosed. "
            "Re-grind finer and dose 18 to 20 grams. If leaks persist with "
            "a properly prepared puck, the group head gasket is likely "
            "worn and should be replaced. Replacement gaskets are "
            "available from the parts catalog."
        ),
    ),
    Section(
        page=10,
        anchor="warranty",
        title="Warranty and Customer Support",
        body=(
            "The AeroBrew 3000 includes a two year limited warranty "
            "covering manufacturing defects. The warranty does not cover "
            "damage caused by failure to descale, use of non-potable "
            "water, or commercial use. To register your warranty or open "
            "a support ticket, visit support.aerobrew.example or call the "
            "toll-free help line printed on the back of the machine."
        ),
    ),
]
