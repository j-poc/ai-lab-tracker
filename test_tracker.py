"""Matching rules for YouTube agent names. No network, no invented view counts."""
import unittest

from datetime import date

from tracker import AGENTS, ALIASES, YT_MAX_SEARCHES, agent_names, yt_names, yt_row, yt_video_matches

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


class AgentNames(unittest.TestCase):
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
