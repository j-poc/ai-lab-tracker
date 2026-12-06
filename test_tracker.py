"""Matching rules for YouTube agent names. No network, no invented view counts."""
import sqlite3
import unittest

from datetime import date, datetime, timedelta, timezone
from unittest import mock

import tracker
from tracker import AGENTS, ALIASES, YT_MAX_SEARCHES, agent_names, hn_chatgpt_work_about_agent, hn_text, meta_muse_about_agent, yt_names, yt_row, yt_video_matches

# The week of 15–21 Nov 2026 counted this film because the channel name is in the title.
# The description is the real one, shortened: a promo code and a URL, not the coding agent.
THAI_TITLE = '"ไม่กลัวก็ไม่ตาย" พาเปิดเรื่องสยองในหนังสั้นสองชุด Remain Calm และ Zygote | The Codex'
THAI_DESC = (
    "พาเปิดเรื่องราวของ 2 หนังสั้นสุดสยอง Remain Calm และ Zygote\n"
    "อย่าลืมใช้โค้ดของทางช่อง ลดเพิ่มอีก 100 บาท https://ophtus.com/codex\n"
    "หรือทักแอดมิน Line: @ophtus แจ้งโค้ด Codex\n"
    "Contact For Work : themoonlightcodex@gmail.com\n"
    "The Codex"
)


class YoutubeAgentMatch(unittest.TestCase):
    def test_thai_horror_film_from_the_codex_channel_does_not_count(self):
        self.assertFalse(yt_video_matches("Codex", THAI_TITLE, THAI_DESC, "The Codex"))

    def test_other_codex_namesakes_do_not_count(self):
        cases = [
            ("ลำนานบทเพลงแห่ง\"นาร์เนีย\" กำเนิดโลกของสิงโตและความชั่วร้ายในชุดขาว | The Codex", "", "The Codex"),
            ("RAS কী? | Law of Attraction | Divine Codex |", "A film about the mind.", "Divine Codex"),
            ("Reality Fracture vs. Strixhaven Codex — Which MTG Bundle Is Worth It?", "Magic: The Gathering bundle review.", "Zwyn's MtG"),
            ("One of the Earliest Greek Manuscripts of 1 Enoch: Codex Panopolitanus", "A Greek manuscript of 1 Enoch.", "Greg Lanier"),
            ("Codex Seraphinianus, raccontato dal suo autore", "An illustrated encyclopedia of an imaginary world.", "PDR"),
            ("ASTELLIA 2: COMPLETE CODEX GUIDE – BEST STATS, ITEM FARMING & ENHANCEMENT TIPS!!", "Item Codex and Collection Codex for a game.", "platyy"),
            ("Called a Reject, He Awakened the Codex That Lets Him Devour Races for Their Powers", "Anime highlight.", "ReelQuest"),
            ("DIA DECISIVO | DÓLAR, BITCOIN E MERCADOS GLOBAIS | CODEX MONEY", "Plano anual. Opere cripto.", "Prof. Walter Silva"),
            ("ANTRÓPIC, DÓLAR, BITCOIN E MERCADOS GLOBAIS EM QUEDA| CODEX MONEY", "Mercados em queda.", "Prof. Walter Silva"),
            ("(Creepypasta) Jurassic Boy Bootleg Game (by Alex Codex)", "A lost-episode story by Alex Codex.", "The Formidable Robot"),
            ("NIGHTMARE LEGION CODEX Made EASY! | Watcher of Realms", "A game boss guide.", "Infernum Gaming"),
            ("Codex of", "The channel posts horror lore.", "Programming Weekly"),  # the channel name is not context
        ]
        for title, description, channel in cases:
            self.assertFalse(yt_video_matches("Codex", title, description, channel), title)

    def test_warhammer_codex_does_not_count_even_with_openai_in_the_description(self):
        self.assertFalse(yt_video_matches(
            "Codex", "Codex review", "A Warhammer 40k army list, and someone says OpenAI.", "Warhammer TV"))

    def test_codex_coding_agent_videos_count(self):
        cases = [
            ("OpenAI Codex Full Course: Beginner to Advanced", "", "Shawn's AI Builds"),
            ("Codex vs Claude Code: Let’s Settle the Debate", "", "Hostinger Academy"),
            ("Codex с нуля — быстрый курс за 10 минут", "Курс по OpenAI Codex: установка и первые задачи.", "Владилен Минин"),
            ("CODEX #4 | Instalación y primeros pasos", "Instalamos Codex CLI y abrimos el primer proyecto.", "pildorasinformaticas"),
            ("【神回】無料AI編集ツール【Codex / ClaudeCode】", "", "AI動画編集"),
            ("Gentle Shell vs Codex: cuánto ahorrás realmente en tareas de código", "", "Gentleman Programming Vods"),
            ("New Ways of Working with Codex — Dominik Kundel & Charlie Guo, OpenAI", "", "AI Engineer"),
            ("OpenAI Codex review | The Codex", "The channel name is branding. The video is about the agent.", "The Codex"),
        ]
        for title, description, channel in cases:
            self.assertTrue(yt_video_matches("Codex", title, description, channel), title)

    def test_codex_title_alone_without_agent_context_does_not_count(self):
        self.assertFalse(yt_video_matches("Codex", "Codex с нуля — быстрый курс за 10 минут", "", "Владилен Минин"))

    def test_chatgpt_work_is_not_how_chatgpt_works(self):
        self.assertFalse(yt_video_matches("ChatGPT Work", "How ChatGPT Works: What Happens After You Press Send?", "", "Know It"))
        self.assertFalse(yt_video_matches(
            "ChatGPT Work", "How Do AI Systems Like ChatGPT Work? A Clear Explanation for Everyone!", "", "dotnet"))
        self.assertTrue(yt_video_matches(
            "ChatGPT Work", "How to Use ChatGPT Work for Finance: Beginner to Pro Tutorial (+ Codex)", "", "Ani Björkström"))
        self.assertTrue(yt_video_matches(
            "ChatGPT Work", "ChatGPT Work: Local Access, Plugin Skills & Office Integrations", "", "Snob Bots"))

    def test_let_grok_build_this_is_not_the_agent(self):
        title = "Want 2–3 More Buyers a Month? Let Grok Build This"
        description = (
            "You connect GoHighLevel to Grok, type one prompt, and Grok builds the whole thing. "
            "Step 3: watch Grok build the form, the 3 pages and the reminder workflow."
        )
        self.assertFalse(yt_video_matches("Grok Build", title, description, "Tristan Horn"))
        self.assertTrue(yt_video_matches("Grok Build", "Grok Build leaks apps and Outlook goes dark worldwide", "", "IBM Technology"))
        self.assertTrue(yt_video_matches("Grok Build", "Grok Build for Non-Coders: What It Can Do Locally", "", "APLittlewolf"))

    def test_other_agent_names_still_match_ordinary_titles(self):
        self.assertTrue(yt_video_matches("Claude Code", "Stop Paying for Claude Code (Use it for FREE!)", "", "Ishan Sharma"))
        self.assertTrue(yt_video_matches("Grok Bot", "The Smartest Way to Manage Your Grok Bots", "", "Van Did This!"))
        self.assertTrue(yt_video_matches("Grok Bot", "Grok Bot 101", "", "Grok"))
        self.assertTrue(yt_video_matches("Muse Code", "Building with Muse Code on Windows", "", "Microsoft Events"))


class YoutubeDotsAndDuet(unittest.TestCase):
    """Titles are real YouTube titles seen on 5 Dec 2026 when the two names were added."""
    def dots(self, title, description=""):
        return yt_video_matches("ChatGPT Dots", title, description, "")

    def test_titles_that_name_openai_or_chatgpt_next_to_dot_count(self):
        for title in [
            "I Tested OpenAI Dots vs Meta Muse. One Is Way More Useful",
            "I Tested OpenAI\u2019s Dots. Here\u2019s My Honest Take.",
            "ChatGPT's NEW Dots: Everything You Need To Know",
            "Meet your dot in ChatGPT | Sarah",
            "ChatGPT Work vs Dots: Are You Using the Right AI for the Job?",
            "Dots Comes To ChatGPT Plus",
            "\U0001f680\u8d85\u8d8aMuse\uff01OpenAI dots\u6df1\u5ea6\u5b9e\u6d4b\uff1aGPT-6 Astra\u9a71\u52a8\u4e91\u7aef\u7535\u8111",
        ]:
            self.assertTrue(self.dots(title), title)
            self.assertTrue(yt_video_matches("OpenAI Dots", title, "", ""), title)

    def test_bare_dots_needs_the_maker_in_the_title_or_beside_the_word_in_the_description(self):
        self.assertTrue(self.dots("Introducing dots, always-on agents built to handle everything.",
                                  "Dots are frontier intelligence that have your back. Meet your dot, a proactive assistant in ChatGPT."))
        self.assertTrue(self.dots("ROBO-DOTS", 'OpenAI launched "dots" today, agents that are "an extension of you".'))
        self.assertFalse(self.dots("Polka dots nail art tutorial", "A tutorial. I also use ChatGPT for captions. " + "More words. " * 20))
        self.assertFalse(self.dots("Getting started with dots"))

    def test_connect_the_dots_is_not_the_agent(self):
        self.assertFalse(self.dots("How ChatGPT can connect the dots in your research"))
        self.assertFalse(self.dots("OpenAI will connect all the dots for you", ""))
        self.assertTrue(self.dots("OpenAI Dots can connect the dots between your apps"))

    def test_claude_duet_uses_the_plain_phrase(self):
        self.assertTrue(yt_video_matches("Claude Duet", "Claude Duet Explained in 5 Minutes", "", ""))
        self.assertFalse(yt_video_matches("Claude Duet", "Flower Duet from Lakm\u00e9 | Claude Debussy", "", ""))
        self.assertFalse(yt_video_matches("Claude Duet", "A duet with my AI assistant", "", ""))


class HackerNewsChatgptWork(unittest.TestCase):
    """Shortened texts from real Hacker News posts (2023 to 2026), plus made-up sentences for edge cases."""

    def counts(self, comment="", title="", url=""):
        return hn_chatgpt_work_about_agent(hn_text({"comment_text": comment, "title": title, "url": url}))

    def test_possessive_and_verb_uses_do_not_count(self):
        for text in (
            "the formalization steps are the fruit of ChatGPT&#x27;s work and not only would I",
            "your use of may be is more of lack of knowledge on how OpenAI and ChatGPT work. Read the Terms of Service",
            "Wasn&#x27;t until I had ChatGPT work on something later and noticed",
            "the only time I had ChatGPT work on something for over 30 min without giving up.",
            "his ChatGPT logs having ChatGPT work with him through understanding",
            "To make ChatGPT work as a search engine requires",
            "How well does chatgpt work in norwegian?",
            "Apps like ChatGPT work just fine, and I have",
            "https:&#x2F;&#x2F;netfutur.re&#x2F;how-does-chatgpt-work-actually",
        ):
            self.assertFalse(self.counts(text), text)
        self.assertFalse(self.counts(title="How Does ChatGPT Work? (Aquinas 101) [video]", url="https://www.youtube.com/watch?v=42I2j7zFHLo"))
        self.assertFalse(self.counts("see <a href=\"https:&#x2F;&#x2F;example.com&#x2F;how-does-chatgpt-work\">this</a>"))

    def test_product_mentions_count(self):
        for text in (
            "I used ChatGPT work to find availabilities",
            "ChatGPT work is basically a personal assistant",
            "I often have ChatGPT Work to arbitrary computation",
            "OpenClaw, Anthropic Copilot, ChatGPT &quot;Work&quot; started working",
            "something like ChatGPT Work with markdown",
            "I use chatgpt work&#x27;s VM as a CI&#x2F;CD runner",
            "Codex&#x2F;ChatGPT Work",
            "How do you use ChatGPT Work?",
            "How do I switch between Codex and ChatGPT Work?",
            "I think ChatGPT work (web) uses the client browser",
            "Astra is available in ChatGPT work, too",
            "you get ChatGPT work and Codex on Plus",
            "you get ChatGPT work on the Plus plan",
            "you get ChatGPT work for $20",
            "That&#x27;s why ChatGPT work is so popular",
            "I like how ChatGPT work handles files",
            "I&#x27;d love to see ChatGPT work add that",
            "Will ChatGPT work support MCP?",
            "Can ChatGPT work edit Excel?",
            "I use ChatGPT work through the browser",
        ):
            self.assertTrue(self.counts(text), text)

    def test_one_real_mention_is_enough(self):
        self.assertTrue(self.counts("I had ChatGPT work on it, then moved to ChatGPT Work."))

    def test_a_link_address_counts_when_the_visible_link_is_cut_short(self):
        cut = '<a href="https:&#x2F;&#x2F;help.openai.com&#x2F;articles&#x2F;20001275-chatgpt-work-and-codex">https:&#x2F;&#x2F;help.openai.com&#x2F;articles&#x2F;20001275-chatgpt...</a>'
        self.assertTrue(self.counts("how OpenAI and ChatGPT work. " + cut))

    def test_only_checked_phrases_ask_for_text_and_drop_hits(self):
        asked = []

        def fake(url, *args, **kwargs):
            asked.append(url)
            return {"hits": [{"objectID": "1", "comment_text": "fruit of ChatGPT&#x27;s work"},
                             {"objectID": "2", "comment_text": "Astra is available in ChatGPT work"}]}

        day = (datetime(2026, 12, 1, tzinfo=timezone.utc), datetime(2026, 12, 2, tzinfo=timezone.utc))
        with mock.patch.object(tracker, "http_json", fake):
            self.assertEqual(tracker.hn_union(["ChatGPT Work"], *day), 1)
            self.assertIn("comment_text", asked[-1])
            self.assertEqual(tracker.hn_union(["ChatGPT"], *day), 2)
            self.assertNotIn("comment_text", asked[-1])


class MetaMuseAgentOnly(unittest.TestCase):
    """Shortened Hacker News posts and YouTube titles from September to December 2026, plus a few made-up or shortened sentences."""

    OTHER = (
        "Meta Muse Ember scores 36 on the Artificial Analysis",
        'use Muse Ember at <a href="https:&#x2F;&#x2F;openrouter.ai&#x2F;meta&#x2F;muse-ember">https:&#x2F;&#x2F;openrouter.ai&#x2F;meta&#x2F;muse-ember</a>',
        "Meta&#x27;s Muse: * Ember - (smallest) * Spark - (medium)",
        "Various AI providers (OpenAI Codex, Facebook&#x2F;Meta Muse Code, Google Gemini)",
        "Make your own Meta Muse &#x2F; AI charm keychain",
        'Meta&#x27;s Muse Charm is on sale now <a href="https:&#x2F;&#x2F;www.engadget.com&#x2F;metas-muse-charm-is-o">https:&#x2F;&#x2F;www.engadget.com&#x2F;metas-muse-...</a>',
        "Meta’s Muse Wonder LLM is very close",
        "built on Meta&#x27;s Muse models",
        "Meta Muse API Tutorial (Part 1)",
        "Who Is This AI Device Even For? - Meta Muse Charm Review",
        "Tech News 2291 | RIP Warren Buffet, Meta Muse Charm, Claude X Apple Watch",
    )
    AGENT = (
        "I let Meta Muse make all major decisions on a weekend trip",
        "Meta&#x27;s Muse is fantastic for web scraping",
        "AI bots wreak havoc https:&#x2F;&#x2F;www.theguardian.com&#x2F;ai-bots-restaurant-bookings-meta-muse",
        "Meta Muse sparked a debate",  # made up: "sparked" is not the Spark model
        "As an experiment I let Meta Muse plan it, using Muse Spark 1.3",
        "I tried the Meta Muse Charm. The Meta Muse app is better.",
        "Meta Muse vs Claude Code",
        "【meta muse】Meta Muse 無料AI",
        "Meta Museの活用事例",
    )

    def test_other_muse_products_do_not_count(self):
        for text in self.OTHER:
            self.assertFalse(meta_muse_about_agent(hn_text({"comment_text": text})), text)

    def test_the_agent_counts(self):
        for text in self.AGENT:
            self.assertTrue(meta_muse_about_agent(hn_text({"comment_text": text})), text)

    def test_only_the_agent_row_drops_videos_that_the_lab_keeps(self):
        videos = [["a", 100, "Meta Muse Charm Review", "x"], ["b", 7, "How to Use Meta Muse", "y"]]
        state = {"ready": True, "end": "2026-12-03", "results": {"Meta Muse|medium": videos, "Meta Muse|long": []}}
        agent = yt_row(state, {}, "ag:ag_muse", ["Meta Muse"], date(2026, 12, 6))
        lab = yt_row(state, {}, "lab:meta", ["Meta Muse"], date(2026, 12, 6))
        self.assertEqual((agent["videos"][0], agent["views"][0], agent["top"]["title"]), (1, 7, "How to Use Meta Muse"))
        self.assertEqual((lab["videos"][0], lab["views"][0]), (2, 107))
        self.assertTrue(yt_video_matches("Meta Muse", "Meta Muse Charm Review"))  # the shared search keeps it

    def test_readings_from_the_old_rule_are_not_compared(self):
        state = {"ready": True, "end": "2026-12-12", "results": {"Meta Muse|medium": [], "Meta Muse|long": []}}
        for old in ([41, 557981], [41, 557981, "Meta Muse"]):
            row = yt_row(state, {"ag:ag_muse": {"2026-12-05": old}}, "ag:ag_muse", ["Meta Muse"], date(2026, 12, 12))
            self.assertEqual(row["views"], [0, None], old)

    def test_only_the_agent_row_reads_hacker_news_posts(self):
        def fake(url, *args, **kwargs):
            return {"hits": [{"objectID": "1", "comment_text": "Meta Muse Charm"}, {"objectID": "2", "comment_text": "Meta Muse"}]}

        day = (datetime(2026, 12, 1, tzinfo=timezone.utc), datetime(2026, 12, 2, tzinfo=timezone.utc))
        with mock.patch.object(tracker, "http_json", fake):
            self.assertEqual(tracker.hn_union(["Meta Muse"], *day), 2)  # the Meta lab total
            self.assertEqual(tracker.hn_union(["Meta Muse"], *day, {"Meta Muse": meta_muse_about_agent}), 1)


class DownloadWeeks(unittest.TestCase):
    """A week of downloads holds seven published days. The numbers are made up: 10 a day.

    The real case: the run of 2 December 2026 read npm before 1 December was published and saved a six-day week."""

    WINDOWS = [(date(2026, 11, 25), date(2026, 12, 1)), (date(2026, 11, 18), date(2026, 11, 24))]

    def collect(self, collect, rows):
        con = sqlite3.connect(":memory:")
        con.execute("CREATE TABLE metrics (date TEXT, company TEXT, metric TEXT, value REAL, PRIMARY KEY(date, company, metric))")
        con.execute("CREATE TABLE kv (key TEXT PRIMARY KEY, value TEXT)")
        with mock.patch.object(tracker, "http_json", lambda url, *a, **k: rows), mock.patch.object(tracker.time, "sleep"), \
                mock.patch.object(tracker, "log"):
            collect(con, self.WINDOWS)
        return con

    def stored(self, con, metric, packages):
        return {d: v / packages for d, v in con.execute(
            "SELECT date, value FROM metrics WHERE company='openai' AND metric=?", (metric,))}

    def npm(self, published_to):
        days = [date(2026, 11, 1) + timedelta(days=i) for i in range(31)]
        rows = {"downloads": [{"day": d.isoformat(), "downloads": 10 if d <= published_to else 0} for d in days]}
        return self.stored(self.collect(tracker.collect_npm, rows), "npm", len(tracker.NPM["openai"]))

    def pypi(self, published_to):
        days = [date(2026, 11, 1) + timedelta(days=i) for i in range(31)]
        rows = {"data": [{"category": "without_mirrors", "date": d.isoformat(), "downloads": 10}
                         for d in days if d <= published_to]}
        return self.stored(self.collect(tracker.collect_pypi, rows), "pypi", len(tracker.PYPI["openai"]))

    def test_a_published_week_ends_on_the_newest_day(self):
        for read in (self.npm, self.pypi):
            with self.subTest(source=read.__name__):
                self.assertEqual(read(date(2026, 12, 1)), {"2026-12-01": 70, "2026-11-24": 70})

    def test_an_unpublished_day_moves_the_weeks_back_instead_of_counting_six_days(self):
        for read in (self.npm, self.pypi):
            with self.subTest(source=read.__name__):
                self.assertEqual(read(date(2026, 11, 30)), {"2026-11-30": 70, "2026-11-23": 70})

    def test_npm_saves_nothing_when_no_recent_day_is_published(self):
        self.assertEqual(self.npm(date(2026, 11, 10)), {})


class GrokBuildRename(unittest.TestCase):
    """Cursor took the name "Grok Build" on 30 Nov 2026. A week before it and a week after it are not comparable."""

    def row(self, end):
        return {"hn": [11, 0], "yt": {"videos": [50, 4], "views": [171624, 1600], "asof": end}}

    def broken(self, end):
        return tracker.break_at_rename(self.row(end), tracker.RENAMED_AGENTS["ag_grok_build"], end)

    def test_previous_week_is_dropped_while_the_two_weeks_cross_the_rename(self):
        for end in ("2026-11-30", "2026-12-04", "2026-12-12"):
            out = self.broken(end)
            self.assertEqual(out["hn"], [11, None], end)
            self.assertEqual((out["yt"]["videos"], out["yt"]["views"]), ([50, None], [171624, None]), end)

    def test_weeks_on_one_side_of_the_rename_stay_comparable(self):
        for end in ("2026-11-29", "2026-12-13"):
            self.assertEqual(self.broken(end), self.row(end), end)

    def test_saved_reading_is_not_changed_and_a_stale_one_uses_its_own_date(self):
        row = self.row("2026-12-04")
        tracker.break_at_rename(row, tracker.RENAMED_AGENTS["ag_grok_build"], "2026-12-04")
        self.assertEqual(row, self.row("2026-12-04"))
        old = {"hn": [3, 2], "stale": {"hn": "2026-11-29"}}
        self.assertEqual(tracker.break_at_rename(old, date(2026, 11, 30), "2026-12-04")["hn"], [3, 2])


class LabRenameInThePage(unittest.TestCase):
    def test_xai_previous_week_is_hidden_on_the_page_and_kept_in_the_saved_reading(self):
        con = sqlite3.connect(":memory:")
        con.execute("create table metrics(date text, company text, metric text, value real, primary key(date, company, metric))")
        con.execute("create table kv(key text primary key, value text)")
        row = {"hn": [68, 42], "hn_bare": [198, 127], "yt": {"videos": [296, 237], "views": [3968460, 3899537], "asof": "2026-12-04"},
               "news": [0.03, 0.05], "wiki": [23947, 21507]}
        saved = {"as_of": "2026-12-04", "labs": {"xai": row, "meta": row}}
        tracker.kv_put(con, "attention", saved)
        labs = tracker.build(con)["attention"]["labs"]
        self.assertEqual((labs["xai"]["hn"], labs["xai"]["hn_bare"], labs["xai"]["yt"]["views"]), ([68, None], [198, None], [3968460, None]))
        self.assertEqual((labs["xai"]["news"], labs["xai"]["wiki"]), ([0.03, 0.05], [23947, 21507]))
        self.assertEqual(labs["meta"], row)
        self.assertEqual(tracker.kv_get(con, "attention"), saved)


class AppRatingsAdded(unittest.TestCase):
    def gained(self, readings):
        con = sqlite3.connect(":memory:")
        con.execute("create table metrics(date text, company text, metric text, value real, primary key(date, company, metric))")
        con.execute("create table kv(key text primary key, value text)")
        for day, value in readings.items():
            tracker.put(con, day, "chatgpt", "app_ratings", value)
        return tracker.build(con)["apps"][0]["gained_7d"]

    def test_the_seven_day_old_reading_is_used_when_there_is_one(self):
        self.assertEqual(self.gained({"2026-11-25": 1000, "2026-11-26": 1600, "2026-12-02": 2300}), 1300)

    def test_a_six_day_old_reading_is_scaled_when_seven_days_are_missing(self):
        self.assertEqual(self.gained({"2026-11-26": 1000, "2026-12-02": 1600}), 700)

    def test_nothing_is_reported_before_six_days(self):
        self.assertIsNone(self.gained({"2026-11-28": 1000, "2026-12-02": 1600}))


class AgentNames(unittest.TestCase):
    def test_no_product_is_counted_by_a_bare_word_that_failed_the_85_percent_rule(self):
        names = {name for product in tracker.PRODUCTS.values() for name in product[2] + product[3]}
        for bare in ("Grok", "Llama", "Muse"):
            self.assertNotIn(bare, names)

    def test_no_agent_is_counted_by_a_bare_everyday_word(self):
        names = {name for agent in AGENTS.values() for name in agent[3] + agent[4]}
        for bare in ("Dots", "Dot", "Duet", "Muse", "Grok", "Work", "Build", "Bot"):
            self.assertNotIn(bare, names)

    def test_every_agent_name_is_also_a_name_of_its_lab_on_youtube(self):
        for key, (name, lab, _tier, _hn, youtube, _npm) in AGENTS.items():
            for term in youtube:
                self.assertIn(term, ALIASES[lab]["yt"], f"{key}: {term}")

    def test_daily_youtube_searches_stay_under_the_cap(self):
        self.assertLessEqual(2 * len(yt_names()), YT_MAX_SEARCHES)

    def test_page_lists_both_name_lists_when_they_differ(self):
        self.assertEqual(agent_names(AGENTS["ag_duet"]), "Claude Duet")
        self.assertEqual(agent_names(AGENTS["ag_grok_bot"]), "Grok Bot (Grok Bot, GrokBot)")
        dots = agent_names(AGENTS["ag_dots"])
        self.assertIn("Hacker News: OpenAI Dots, ChatGPT Dots, OpenAI Dot, ChatGPT Dot", dots)
        self.assertIn("YouTube: OpenAI Dots, ChatGPT Dots", dots)


class YoutubeComparison(unittest.TestCase):
    def state(self):
        return {"ready": True, "end": "2026-12-04", "results": {
            f"{name}|{length}": [["v1", 100, "Claude Duet today", "ch"]] for name in ("A", "B") for length in ("medium", "long")}}

    def test_a_reading_made_with_other_names_is_not_a_comparison(self):
        today = date(2026, 12, 5)
        hist = {"lab:x": {"2026-11-28": [3, 300, "A"]}}
        row = yt_row(self.state(), hist, "lab:x", ["A", "B"], today)
        self.assertEqual(row["views"], [100, None])
        self.assertEqual(hist["lab:x"]["2026-12-05"][2], "A|B")

    def test_the_same_names_compare(self):
        today = date(2026, 12, 5)
        hist = {"lab:x": {"2026-11-28": [3, 300, "A|B"]}}
        self.assertEqual(yt_row(self.state(), hist, "lab:x", ["A", "B"], today)["views"], [100, 300])

    def test_old_readings_without_names_still_compare_except_for_the_openai_list(self):
        today = date(2026, 12, 5)
        hist = {"lab:x": {"2026-11-28": [3, 300]}, "lab:openai": {"2026-11-28": [3, 300]}}
        self.assertEqual(yt_row(self.state(), hist, "lab:x", ["A", "B"], today)["views"], [100, 300])
        self.assertEqual(yt_row(self.state(), hist, "lab:openai", ["A", "B"], today)["views"], [100, None])


if __name__ == "__main__":
    unittest.main()
