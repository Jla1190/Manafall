#!/usr/bin/env python3
"""Guardrails for captions, tactics, and clip selection."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
TACTICS = json.loads((HERE / "tactics.json").read_text(encoding="utf-8"))["tactics"]


class CaptionTests(unittest.TestCase):
    def test_every_tactic_points_at_site_and_itch(self) -> None:
        for tactic in TACTICS:
            caption = tactic["caption"]
            with self.subTest(tactic=tactic["id"]):
                self.assertIn("jla1190.github.io/manafall-website", caption)
                self.assertIn("orangejuice90.itch.io/manafall", caption)
                self.assertLessEqual(len(tactic["hashtags"]), 5)
                self.assertIn("#Manafall", tactic["hashtags"])
                self.assertLessEqual(len(caption), 2200)
                self.assertNotIn("mega.nz", caption.lower())

    def test_config_urls(self) -> None:
        self.assertEqual(CONFIG["account"], "@manafalltiktoc")
        self.assertTrue(CONFIG["websiteUrl"].startswith("https://"))
        self.assertTrue(CONFIG["itchUrl"].startswith("https://"))
        self.assertTrue(CONFIG["androidDownloadPage"].startswith("https://"))
        self.assertIn("#download", CONFIG["androidDownloadPage"])

    def test_retry_blocked_post_keeps_tactic(self) -> None:
        import post

        log = [
            {
                "tacticId": "curiosity_gap",
                "clip": "manafall-stills-curiosity-gap.mp4",
                "status": "blocked_no_credentials",
            }
        ]
        tactic = post.next_tactic(log)
        self.assertEqual(tactic["id"], "curiosity_gap")

    def test_posted_tactics_rotate(self) -> None:
        import post

        log = [{"tacticId": "curiosity_gap", "status": "posted"}]
        tactic = post.next_tactic(log, weekday=2)
        self.assertEqual(tactic["id"], "lore_drop")

    def test_new_experiment_tactics_exist(self) -> None:
        ids = [t["id"] for t in TACTICS]
        self.assertIn("listicle_three", ids)
        self.assertIn("pov_ash", ids)
        self.assertIn("weekend_island", ids)
        self.assertIn("stitch_this", ids)
        self.assertIn("save_this", ids)
        self.assertIn("phone_first", ids)
        self.assertIn("breath_pick", ids)
        self.assertIn("home_claim", ids)
        self.assertIn("curse_pick", ids)
        self.assertIn("fyp_broad", ids)
        self.assertIn("sprite_catch", ids)
        self.assertIn("every_night", ids)
        self.assertIn("lan_host", ids)
        self.assertIn("i_built_this", ids)
        self.assertIn("its_actually_free", ids)
        self.assertIn("cozy_then_horror", ids)
        self.assertIn("lore_library", ids)
        self.assertIn("not_on_steam", ids)
        self.assertIn("empty_tonight", ids)
        self.assertIn("one_more_night", ids)
        self.assertIn("skip_the_inbox", ids)
        self.assertIn("two_nights_left", ids)
        self.assertIn("one_night_left", ids)
        self.assertIn("sunday_scaries", ids)
        self.assertIn("for_you_if", ids)
        self.assertIn("green_flags", ids)
        self.assertIn("skip_the_table", ids)
        self.assertIn("while_they_cook", ids)
        self.assertIn("skip_the_cart", ids)
        self.assertIn("play_the_indie", ids)
        self.assertIn("skip_the_code", ids)
        self.assertIn("inbox_full_of_codes", ids)
        self.assertIn("giving_tuesday", ids)
        self.assertIn("december_nights", ids)
        self.assertEqual(ids[-1], "dark_by_five")
        self.assertLessEqual(len(ids), 41)

    def test_blocked_retry_prefers_new_gameplay(self) -> None:
        import post
        from pathlib import Path

        log = [
            {
                "tacticId": "curiosity_gap",
                "clip": "manafall-stills-curiosity-gap.mp4",
                "status": "blocked_no_credentials",
            }
        ]
        stills = Path("manafall-stills-curiosity-gap.mp4")
        gameplay = Path("tavern-first-night.mp4")
        chosen = post.next_clip(log, [stills, gameplay])
        self.assertEqual(chosen.name, "tavern-first-night.mp4")
        chosen_stills_only = post.next_clip(log, [stills])
        self.assertEqual(chosen_stills_only.name, "manafall-stills-curiosity-gap.mp4")

    def test_weekend_prefers_session_invite_after_a_real_post(self) -> None:
        import post

        log = [{"tacticId": "curiosity_gap", "status": "posted"}]
        tactic = post.next_tactic(log, weekday=5)
        self.assertEqual(tactic["id"], "weekend_island")
        weekday_run = post.next_tactic(log, weekday=2)
        self.assertEqual(weekday_run["id"], "lore_drop")

    def test_ab_poll_sits_in_first_caption(self) -> None:
        first = TACTICS[0]
        self.assertEqual(first["id"], "curiosity_gap")
        self.assertIn("Comment A or B", first["caption"])

    def test_phone_first_sells_android_without_mega_links(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "phone_first")
        caption = tactic["caption"]
        self.assertIn("Android", caption)
        self.assertIn("Windows", caption)
        self.assertIn("#AndroidGames", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)

    def test_breath_pick_is_a_four_option_magic_poll(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "breath_pick")
        caption = tactic["caption"]
        for breath in ("Ember", "Rime", "Verdure", "Hollow"):
            self.assertIn(breath, caption)
        self.assertIn("A =", caption)
        self.assertIn("D =", caption)
        self.assertIn("#MagicSystem", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())

    def test_home_claim_sells_base_building(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "home_claim")
        caption = tactic["caption"]
        self.assertIn("house", caption.lower())
        self.assertIn("Warden Core", caption)
        self.assertIn("#BaseBuilding", tactic["hashtags"])
        self.assertIn("Comment", caption)
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_curse_pick_is_vampire_werewolf_poll(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "curse_pick")
        caption = tactic["caption"]
        self.assertIn("Vampire", caption)
        self.assertIn("Werewolf", caption)
        self.assertIn("mutually exclusive", caption.lower())
        self.assertIn("Comment A or B", caption)
        self.assertIn("#Werewolf", tactic["hashtags"])
        self.assertIn("#Vampire", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_sprite_catch_sells_rune_companions(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "sprite_catch")
        caption = tactic["caption"]
        self.assertIn("Rune Sprite", caption)
        self.assertIn("Comment", caption)
        self.assertIn("#CreatureCollector", tactic["hashtags"])
        for kind in ("Emberkin", "Frostlash", "Voidwisp"):
            self.assertIn(kind, caption)
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_every_night_is_horror_seasonal(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "every_night")
        caption = tactic["caption"]
        self.assertIn("Halloween", caption)
        self.assertIn("Nightlings", caption)
        self.assertIn("Comment", caption)
        self.assertIn("#Halloween", tactic["hashtags"])
        self.assertIn("#SurvivalHorror", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_lan_host_sells_coop_without_mega_links(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "lan_host")
        caption = tactic["caption"]
        self.assertIn("host", caption.lower())
        self.assertIn("7777", caption)
        self.assertIn("Comment", caption)
        self.assertIn("#CoopGaming", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_i_built_this_targets_gamedev_scrollers(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "i_built_this")
        caption = tactic["caption"]
        self.assertIn("I built", caption)
        self.assertIn("Comment", caption)
        self.assertIn("#gamedev", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_its_actually_free_sells_zero_price_without_mega_links(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "its_actually_free")
        caption = tactic["caption"]
        self.assertIn("free", caption.lower())
        self.assertIn("Comment 0", caption)
        self.assertIn("#FreeGames", tactic["hashtags"])
        self.assertIn("Windows", caption)
        self.assertIn("Android", caption)
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_cozy_then_horror_is_contrast_bait(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "cozy_then_horror")
        caption = tactic["caption"]
        self.assertIn("cozy", caption.lower())
        self.assertIn("Nightlings", caption)
        self.assertIn("Comment", caption)
        self.assertIn("#CozyGame", tactic["hashtags"])
        self.assertIn("#SurvivalHorror", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_lore_library_sells_readable_books(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "lore_library")
        caption = tactic["caption"]
        self.assertIn("3,500", caption)
        self.assertIn("books", caption.lower())
        self.assertIn("Comment", caption)
        self.assertIn("#FantasyBooks", tactic["hashtags"])
        self.assertIn("#Worldbuilding", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_not_on_steam_sells_itch_discovery(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "not_on_steam")
        caption = tactic["caption"]
        self.assertIn("not on Steam", caption)
        self.assertIn("itch.io", caption.lower())
        self.assertIn("Comment ITCH", caption)
        self.assertIn("#Itchio", tactic["hashtags"])
        self.assertIn("#HiddenGem", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_empty_tonight_is_saturday_fomo(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "empty_tonight")
        caption = tactic["caption"]
        self.assertIn("empty tonight", caption.lower())
        self.assertIn("Comment IN", caption)
        self.assertIn("#SaturdayNight", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_one_more_night_is_sunday_save(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "one_more_night")
        caption = tactic["caption"]
        self.assertIn("still on that machine", caption.lower())
        self.assertIn("Play Offline", caption)
        self.assertIn("Comment STAY", caption)
        self.assertIn("#SundayGamer", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_skip_the_inbox_is_monday_after_work(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "skip_the_inbox")
        caption = tactic["caption"]
        self.assertIn("Don't open Slack", caption)
        self.assertIn("Comment RAID", caption)
        self.assertIn("after work", caption.lower())
        self.assertIn("#MondayGamer", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_two_nights_left_is_tuesday_midweek(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "two_nights_left")
        caption = tactic["caption"]
        self.assertIn("Two nights until the weekend", caption)
        self.assertIn("Comment TONIGHT", caption)
        self.assertIn("#TuesdayGamer", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_one_night_left_is_wednesday_midweek(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "one_night_left")
        caption = tactic["caption"]
        self.assertIn("One night until Friday", caption)
        self.assertIn("Comment DUSK", caption)
        self.assertIn("#WednesdayGamer", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_sunday_scaries_is_alarm_vs_island(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "sunday_scaries")
        caption = tactic["caption"]
        self.assertIn("Tomorrow has an alarm", caption)
        self.assertIn("Nightlings", caption)
        self.assertIn("Comment ALARM or ISLAND", caption)
        self.assertIn("#SundayScaries", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_for_you_if_is_audience_filter(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "for_you_if")
        caption = tactic["caption"]
        self.assertIn("This is for you if", caption)
        self.assertIn("no battle pass", caption.lower())
        self.assertIn("Comment ME", caption)
        self.assertIn("#ThisIsForYou", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_green_flags_is_trend_list_bait(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "green_flags")
        caption = tactic["caption"]
        self.assertIn("Green flags in a survival game", caption)
        self.assertIn("no battle pass", caption.lower())
        self.assertIn("actually free", caption.lower())
        self.assertIn("Comment HEART", caption)
        self.assertIn("#GreenFlags", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_skip_the_table_is_thanksgiving_eve(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "skip_the_table")
        caption = tactic["caption"]
        self.assertIn("Tomorrow is a feast", caption)
        self.assertIn("Skip the table", caption)
        self.assertIn("Nightlings", caption)
        self.assertIn("Comment TABLE or ISLAND", caption)
        self.assertIn("#ThanksgivingEve", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_while_they_cook_is_thanksgiving_morning(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "while_they_cook")
        caption = tactic["caption"]
        self.assertIn("They're in the kitchen", caption)
        self.assertIn("already hunting", caption)
        self.assertIn("Nightlings", caption)
        self.assertIn("Comment COOK or RAID", caption)
        self.assertIn("#Thanksgiving", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_skip_the_cart_is_black_friday_free(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "skip_the_cart")
        caption = tactic["caption"]
        self.assertIn("already $0", caption)
        self.assertIn("70% off", caption)
        self.assertIn("Skip the cart", caption)
        self.assertIn("Nightlings", caption)
        self.assertIn("Comment FREE or CART", caption)
        self.assertIn("#BlackFriday", tactic["hashtags"])
        self.assertIn("#FreeGames", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_play_the_indie_is_small_business_saturday(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "play_the_indie")
        caption = tactic["caption"]
        self.assertIn("solo dev", caption.lower())
        self.assertIn("already $0", caption)
        self.assertIn("Small Business Saturday", caption)
        self.assertIn("Comment INDIE", caption)
        self.assertIn("#SmallBusinessSaturday", tactic["hashtags"])
        self.assertIn("#IndieDev", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_skip_the_code_is_cyber_monday_eve(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "skip_the_code")
        caption = tactic["caption"]
        self.assertIn("already $0", caption)
        self.assertIn("coupon code", caption.lower())
        self.assertIn("Skip the code", caption)
        self.assertIn("Nightlings", caption)
        self.assertIn("Comment CODE or RAID", caption)
        self.assertIn("#CyberMonday", tactic["hashtags"])
        self.assertIn("#FreeGames", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_inbox_full_of_codes_is_cyber_monday(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "inbox_full_of_codes")
        caption = tactic["caption"]
        self.assertIn("already $0", caption)
        self.assertIn("coupon codes", caption.lower())
        self.assertIn("Cyber Monday", caption)
        self.assertIn("Nightlings", caption)
        self.assertIn("Comment CODE or RAID", caption)
        self.assertIn("#CyberMonday", tactic["hashtags"])
        self.assertIn("#FreeGames", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_giving_tuesday_is_already_free(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "giving_tuesday")
        caption = tactic["caption"]
        self.assertIn("already $0", caption)
        self.assertIn("Giving Tuesday", caption)
        self.assertIn("Nightlings", caption)
        self.assertIn("Comment GIVE or RAID", caption)
        self.assertIn("#GivingTuesday", tactic["hashtags"])
        self.assertIn("#FreeGames", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_december_nights_are_longest(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "december_nights")
        caption = tactic["caption"]
        self.assertIn("December nights are the longest", caption)
        self.assertIn("Nightlings", caption)
        self.assertIn("Comment DARK or RAID", caption)
        self.assertIn("solstice", caption.lower())
        self.assertIn("#December", tactic["hashtags"])
        self.assertIn("#SurvivalHorror", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)

    def test_dark_by_five_is_thursday_winter(self) -> None:
        tactic = next(t for t in TACTICS if t["id"] == "dark_by_five")
        caption = tactic["caption"]
        self.assertIn("already dark by five", caption.lower())
        self.assertIn("Nightlings", caption)
        self.assertIn("Don't wait for Friday", caption)
        self.assertIn("Comment FIVE or RAID", caption)
        self.assertIn("#ThursdayGamer", tactic["hashtags"])
        self.assertIn("#WinterGaming", tactic["hashtags"])
        self.assertNotIn("mega.nz", caption.lower())
        self.assertIn("jla1190.github.io/manafall-website", caption)
        self.assertIn("orangejuice90.itch.io/manafall", caption)


if __name__ == "__main__":
    unittest.main()
