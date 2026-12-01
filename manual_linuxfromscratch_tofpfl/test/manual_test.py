from test.TestBase import WorldTestBase
from ..Game import game_name
from ..Locations import victory_names
from BaseClasses import CollectionState

BASE_LFS_VICTORY = "11.3. Rebooting the System"
DAILY_DRIVER_VICTORY = "BLFS.7. A Daily Driver"
BLFS_ITEMS = ["Xorg Server", "Wayland", "GTK 3", "Desktop Environment", "Web Browser"]
# "__Victory__" is the locked item placed on the chosen goal location;
# counting it directly would trivialize victory checks.
NEVER_COLLECT = BLFS_ITEMS + ["__Victory__"]


class ManualTest(WorldTestBase):
    game = game_name

    def state_with_all_but(self, excluded):
        """State containing every item except `excluded`, added directly to
        prog_items so CollectionState's advancement sweep can't refill them."""
        state = CollectionState(self.multiworld)
        for item in self.multiworld.get_items():
            if item.name not in excluded:
                state.add_item(item.name, self.player)
        return state


class ManualDefaultOptionsTest(ManualTest):
    """No goal configured: must default to Daily Driver (extended goal)."""

    @property
    def run_default_tests(self) -> bool:
        return True

    def test_default_goal_is_daily_driver(self):
        self.assertEqual(int(self.world.options.goal), victory_names.index(DAILY_DRIVER_VICTORY))
        names = {loc.name for loc in self.multiworld.get_locations()}
        self.assertIn(DAILY_DRIVER_VICTORY, names)
        self.assertNotIn(BASE_LFS_VICTORY, names)


class ManualBaseLFSGoalTest(ManualTest):
    """goal = Base LFS (Fast Goal): victory is the base system reboot only."""

    options = {"goal": 0}

    def test_victory_is_base_lfs_only(self):
        names = {loc.name for loc in self.multiworld.get_locations()}
        self.assertIn(BASE_LFS_VICTORY, names)
        self.assertNotIn(DAILY_DRIVER_VICTORY, names)

    def test_blfs_content_still_present(self):
        names = {loc.name for loc in self.multiworld.get_locations()}
        for loc in ("BLFS.2. Xorg Server", "BLFS.3. Wayland", "BLFS.4. GTK 3",
                    "BLFS.5. Desktop Environment", "BLFS.6. Web Browser"):
            self.assertIn(loc, names)

    def test_victory_reachable_without_blfs_items(self):
        state = self.state_with_all_but(NEVER_COLLECT)
        self.assertTrue(state.can_reach(BASE_LFS_VICTORY, "Location", self.player))


class ManualDailyDriverGoalTest(ManualTest):
    """goal = Daily Driver (Extended Goal): victory needs the BLFS desktop."""

    options = {"goal": 1}

    def test_victory_is_daily_driver_only(self):
        names = {loc.name for loc in self.multiworld.get_locations()}
        self.assertIn(DAILY_DRIVER_VICTORY, names)
        self.assertNotIn(BASE_LFS_VICTORY, names)

    def test_victory_requires_blfs_items(self):
        state = self.state_with_all_but(NEVER_COLLECT)
        self.assertFalse(state.can_reach(DAILY_DRIVER_VICTORY, "Location", self.player))
        for name in ("Xorg Server", "Desktop Environment", "Web Browser"):
            state.add_item(name, self.player)
        self.assertTrue(state.can_reach(DAILY_DRIVER_VICTORY, "Location", self.player))
