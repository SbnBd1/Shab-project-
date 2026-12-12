# 🤖 Shab Alert Bot — সেটআপ গাইড

প্রতিদিন সকালে (প্যারিস সময় শীতে ৭টা, গ্রীষ্মে ৮টা) এই বট অটোমেটিক:
- 📰 ফ্রান্সের প্রধান খবর (France Info + Le Monde)
- 💼 Fontenay-sous-Bois-এর চাকরির সার্চ লিংক (France Travail, Hellowork, Indeed)

আপনার Telegram-এ পাঠাবে এবং ওয়েব ড্যাশবোর্ড আপডেট করবে:
**https://sbnbd1.github.io/Shab-project-/dashboard/**

সবকিছু GitHub Actions-এ ফ্রি চলে। একবার নিচের সেটআপ করলেই হবে।

---

## ধাপ ১ — Telegram বট বানান (২ মিনিট)

1. Telegram-এ **@BotFather** খুঁজে চ্যাট খুলুন
2. লিখুন: `/newbot`
3. বটের নাম দিন, যেমন: `Shab Alert`
4. ইউজারনেম দিন, শেষে `bot` থাকতে হবে, যেমন: `shab_alert_bot`
5. BotFather একটা **token** দেবে (লম্বা কোডের মতো দেখতে)

⚠️ **Token কাউকে দেবেন না, চ্যাটে পাঠাবেন না।** শুধু ধাপ ৩-এ GitHub-এর গোপন জায়গায় বসাবেন।

## ধাপ ২ — আপনার Chat ID নিন

1. নিজের নতুন বটকে Telegram-এ একটা মেসেজ পাঠান (যেমন: `hi`)
2. Telegram-এ **@userinfobot** খুঁজে `/start` লিখুন — সে আপনার **Id** নম্বর দেবে
3. সেই নম্বরটাই আপনার Chat ID

## ধাপ ৩ — GitHub-এ গোপন তথ্য বসান

1. ব্রাউজারে যান: **https://github.com/SbnBd1/Shab-project-/settings/secrets/actions**
2. **New repository secret** চাপুন
3. Name: `TELEGRAM_BOT_TOKEN` — Secret: ধাপ ১-এর token — **Add secret**
4. আবার **New repository secret**
5. Name: `TELEGRAM_CHAT_ID` — Secret: ধাপ ২-এর নম্বর — **Add secret**

## ধাপ ৪ — টেস্ট করুন

1. যান: **https://github.com/SbnBd1/Shab-project-/actions**
2. বামে **Daily Job & News Alert** বেছে নিন
3. **Run workflow** → **Run workflow** চাপুন
4. ১ মিনিটের মধ্যে Telegram-এ মেসেজ আসার কথা ✅

এরপর থেকে প্রতিদিন সকালে নিজে নিজেই চলবে।

---

## জানা দরকার

- **চাকরির লিংক কেন, সরাসরি চাকরির তালিকা নয়?** France Travail-এর অফিসিয়াল API ব্যবহার করতে আলাদা developer অ্যাকাউন্ট লাগে। লিংকগুলো আপনার এলাকা ও পদের জন্য আগে থেকে সাজানো — চাপ দিলেই আজকের চাকরি দেখবেন। চাইলে পরে API যোগ করা যাবে।
- **খবর** সরাসরি France Info ও Le Monde-এর পাবলিক RSS থেকে আসে।
- GitHub-এর নিয়ম: রিপোতে ৬০ দিন কোনো activity না থাকলে scheduled workflow বন্ধ হয়ে যেতে পারে। মাঝে মাঝে কিছু আপডেট হলেই চলবে।
- সময় বদলাতে চাইলে `.github/workflows/daily-alert.yml` ফাইলে `cron` লাইন বদলান (UTC সময়ে লিখতে হয়)।
