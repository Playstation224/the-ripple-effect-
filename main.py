import streamlit as st
from PIL import Image, ImageDraw

st.set_page_config(page_title="The Ripple Effect", page_icon="🌐", layout="centered")


def rerun_app():
    if hasattr(st, "rerun"):
        st.rerun()
    elif hasattr(st, "experimental_rerun"):
        st.experimental_rerun()


def render_button(label: str, key: str) -> bool:
    try:
        return st.button(label, key=key, use_container_width=True)
    except TypeError:
        return st.button(label, key=key)


def render_image(img: Image.Image, caption: str):
    try:
        st.image(img, caption=caption, use_container_width=True)
    except TypeError:
        st.image(img, caption=caption, use_column_width=True)


@st.cache_resource
def load_nlp_models():
    try:
        import torch
        from transformers import AutoTokenizer, AutoModelForSequenceClassification

        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        emo_tok = AutoTokenizer.from_pretrained("j-hartmann/emotion-english-distilroberta-base")
        emo_mod = AutoModelForSequenceClassification.from_pretrained("j-hartmann/emotion-english-distilroberta-base").to(device)
        emo_mod.eval()

        tox_tok = AutoTokenizer.from_pretrained("unitary/toxic-bert")
        tox_mod = AutoModelForSequenceClassification.from_pretrained("unitary/toxic-bert").to(device)
        tox_mod.eval()
        return {"loaded": True, "torch": torch, "device": device, "emo": (emo_tok, emo_mod), "tox": (tox_tok, tox_mod)}
    except Exception:
        return {"loaded": False}


def generate_scene_visual(theme: str, header: str, bubble_1: str, bubble_2: str, mood: str) -> Image.Image:
    palettes = {
        "night": ((20, 27, 45), (34, 45, 72), (99, 179, 237), (55, 65, 95), (220, 76, 100)),
        "sad": ((45, 32, 38), (68, 46, 56), (246, 173, 85), (88, 60, 72), (180, 65, 85)),
        "quiet": ((38, 44, 54), (56, 65, 79), (160, 174, 192), (74, 85, 104), (113, 128, 150)),
        "warm": ((24, 52, 46), (35, 78, 68), (72, 187, 120), (47, 102, 89), (56, 161, 105)),
        "hope": ((28, 58, 82), (42, 85, 118), (246, 224, 94), (56, 112, 152), (72, 187, 120)),
        "danger": ((48, 18, 24), (74, 28, 36), (252, 129, 129), (98, 38, 48), (197, 48, 48)),
    }
    bg, card, accent, b1, b2 = palettes.get(theme, palettes["night"])
    img = Image.new("RGB", (760, 280), color=bg)
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle(((24, 18), (736, 262)), radius=16, fill=card, outline=accent, width=3)
    draw.rounded_rectangle(((42, 34), (718, 70)), radius=10, fill=bg)
    draw.text((56, 46), header[:76], fill=accent)
    draw.rounded_rectangle(((50, 88), (600, 146)), radius=12, fill=b1)
    draw.text((66, 110), bubble_1[:66], fill=(245, 247, 250))
    draw.rounded_rectangle(((160, 160), (710, 218)), radius=12, fill=b2)
    draw.text((176, 182), bubble_2[:66], fill=(255, 255, 255))
    draw.text((50, 232), f"Emotional Atmosphere: {mood}", fill=accent)
    return img


STORIES = {
    "s1": {
        "title": "Story 1: The Class Group Chat (Cyberbullying)",
        "harm": ("forward it", "share it", "send it", "post it", "spread it"),
        "good": ("stop", "delete", "not cool", "apologize", "sorry", "help", "support", "message aarav", "dm", "stand up", "report", "teacher", "defend", "talk to him", "are you okay", "kind"),
        "passive": ("ignore", "mute", "sleep", "nothing", "stay quiet", "leave it"),
        "routes": {"start": ("upstander", "bystander", "forward"), "default": ("end_repair", "end_bystander", "end_regret")},
        "nodes": {
            "start": {
                "title": "Scene 1: The Late-Night Meme",
                "badge": "11:15 PM | Class 9B Unofficial Group | 42 Unread",
                "vis": ("night", "CLASS 9B CHAT | 11:15 PM", "Classmate: (Posts edited funny photo of Aarav)", "Friend (@You): Bro share this to Section A group!", "Peer Pressure & Vulnerability"),
                "story": "Someone just posted an edited, embarrassing photo of Aarav in your class group chat. Five classmates replied with laughing emojis, and a friend tags you: 'Bro, share this to the other section!'",
                "choices": {
                    "Forward it to the other group to fit in": ("forward", -30, -20),
                    "Mute the chat and go to sleep": ("bystander", -10, -5),
                    "DM Aarav privately & change the topic in the group": ("upstander", +25, +15),
                },
            },
            "forward": {
                "title": "Scene 2: Viral by Morning",
                "badge": "8:00 AM | School Corridor | Whispers",
                "vis": ("sad", "SCHOOL CORRIDOR | 8:00 AM", "Whispers: 'Did you see that Aarav meme?'", "Aarav walks alone looking down at his shoes...", "Isolation & Guilt"),
                "story": "By morning, the meme reached three classes. Aarav skips first period and avoids eye contact with everyone.",
                "choices": {
                    "Apologize to Aarav honestly & ask admin to delete it": ("end_repair", +20, +10),
                    "Pretend you had nothing to do with it": ("end_regret", -20, -15),
                },
            },
            "bystander": {
                "title": "Scene 2: The Quiet Morning",
                "badge": "8:15 AM | Classroom Desk | Unspoken Tension",
                "vis": ("quiet", "CLASSROOM 9B | 8:15 AM", "40 'Seen' ticks in chat, 0 defenses.", "Aarav sits alone at the back bench looking exhausted.", "Awkward Silence"),
                "story": "You didn't share it, so you feel safe. At school, Aarav sits alone looking anxious while everyone pretends nothing happened.",
                "choices": {
                    "Walk over during break and ask if he's okay": ("end_repair", +25, +15),
                    "Stay with your usual group so things don't get awkward": ("end_bystander", -10, -5),
                },
            },
            "upstander": {
                "title": "Scene 2: Breaking the Chain",
                "badge": "11:22 PM | Direct Message | Relief",
                "vis": ("warm", "DIRECT MESSAGE | 11:22 PM", "You: Hey Aarav, saw that post. We got your back.", "Aarav: Thanks so much... I was panicking about tomorrow.", "Relief & Friendship"),
                "story": "You steer the group chat away from the photo and DM Aarav privately. He replies: 'Thanks, I was actually panicking about coming to school tomorrow.'",
                "choices": {
                    "Meet him at the school gate tomorrow morning": ("end_upstander", +20, +20),
                },
            },
            "end_upstander": {"title": "Outcome: The Upstander Effect", "badge": "Concept: Active Empathy", "vis": ("hope", "OUTCOME: UPSTANDER EFFECT", "Meme died out overnight.", "Aarav walks into school smiling.", "Empowerment"), "story": "Because you stepped in early, the meme died out overnight.", "takeaway": "When just ONE peer speaks up, cyberbullying stops over 50% of the time.", "choices": {}},
            "end_repair": {"title": "Outcome: Accountability & Repair", "badge": "Concept: Digital Accountability", "vis": ("warm", "OUTCOME: ACCOUNTABILITY", "Post deleted; sincere apology made.", "Aarav: 'Thanks for caring enough to talk to me.'", "Healing & Trust"), "story": "Aarav appreciated your honesty and the post was removed.", "takeaway": "Owning up offline rebuilds trust and protects peer wellbeing.", "choices": {}},
            "end_bystander": {"title": "Outcome: The Silent Audience", "badge": "Concept: Bystander Effect", "vis": ("quiet", "OUTCOME: SILENT AUDIENCE", "Nobody posted again, yet nobody reached out.", "40 silent ticks feel like 40 agreements.", "Loneliness"), "story": "Silence in a group chat often feels like agreement to the person being targeted.", "takeaway": "Even a short private DM shows a targeted peer they aren't alone.", "choices": {}},
            "end_regret": {"title": "Outcome: The Digital Footprint", "badge": "Concept: Permanence", "vis": ("danger", "OUTCOME: DIGITAL FOOTPRINT", "Screenshots reached the school counselor.", "A '2-second joke' created lasting hurt.", "Consequences"), "story": "Screenshots reached the counselor, turning a quick forward into real harm.", "takeaway": "Screens hide facial expressions—remember a real human feels every notification.", "choices": {}},
        },
        "quiz": (
            {"q": "1. Why can staying completely silent in a group chat hurt a bullied classmate?", "opts": ("It drains phone battery", "Silent 'Seen' ticks often feel like everyone agrees with the bully", "Chats delete silent users"), "ans": 1, "exp": "Without facial cues, victims often interpret silence as approval."},
            {"q": "2. What is the best way to stop a mean meme in a class chat?", "opts": ("Start an insult war", "Forward it to ask others", "Change the topic publicly and DM the target privately"), "ans": 2, "exp": "Removing the audience while supporting the target stops escalation."},
        ),
    },
    "s2": {
        "title": "Story 2: The Fake AI Voice Note (Deepfakes)",
        "harm": ("forward", "share", "spread", "post on story", "viral", "send to everyone"),
        "good": ("verify", "check", "fake", "ai", "deepfake", "ask riya", "confirm", "warn", "stop", "fact check", "report", "delete", "teacher"),
        "passive": ("ignore", "listen", "nothing", "save it"),
        "routes": {"start": ("verify", "wait", "spread"), "default": ("end_truth", "end_rumor", "end_panic")},
        "nodes": {
            "start": {
                "title": "Scene 1: The Shocking Audio Clip",
                "badge": "4:30 PM | Forwarded Many Times | Voice Note (0:14)",
                "vis": (
                "night", "FORWARDED MANY TIMES | VOICE.MP3", "Rumor: 'Listen! Riya is insulting our sports team!'",
                "Caption: 'Share before she deletes this!!'", "Shock & AI Deception"),
                "story": "A 14-second voice note goes viral sounding like Class Captain Riya insulting the school team—though her voice sounds slightly robotic.",
            }
        }
    }
}
