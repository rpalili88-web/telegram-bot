from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
import pandas as pd
import logging

# =====================
# LOGGING (WAJIB)
# =====================
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# =====================
# TOKEN BOT
# =====================
import os

TOKEN = os.getenv("TOKEN")

# =====================
# LOAD DATA EXCEL
# =====================
try:
    df = pd.read_excel("TEKNIS R.xlsx")
    df = df.fillna("-")
except Exception as e:
    print("❌ Gagal membaca Excel:", e)
    exit()

# =====================
# /start
# =====================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "🤖 *Bot aktif!*\n\n"
        "Ketik kata kunci kendaraan untuk mencari data.\n"
        "Contoh:\n"
        "`carry`\n"
        "`st 150`\n\n"
        "Balas dengan *angka* untuk melihat detail.",
        parse_mode="Markdown"
    )

# =====================
# CARI DATA (TEKS)
# =====================
async def cari(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower().strip()

    hasil = df[df["Type Kendaraan"].astype(str).str.lower().str.contains(text)]

    if hasil.empty:
        await update.message.reply_text("❌ Data tidak ditemukan")
        return

    context.user_data["hasil"] = hasil.reset_index(drop=True)

    pesan = f"🔍 *Ditemukan {len(hasil)} data:*\n\n"
    for i in range(len(hasil)):
        pesan += f"{i+1}. {hasil.iloc[i]['Type Kendaraan']}\n"

    pesan += "\nBalas *ANGKA* untuk melihat detail"
    await update.message.reply_text(pesan, parse_mode="Markdown")

# =====================
# PILIH ANGKA
# =====================
async def pilih_angka(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if "hasil" not in context.user_data:
        await update.message.reply_text("❗ Silakan cari data terlebih dahulu")
        return

    try:
        index = int(update.message.text) - 1
    except ValueError:
        return

    hasil = context.user_data["hasil"]

    if index < 0 or index >= len(hasil):
        await update.message.reply_text("❌ Nomor tidak valid")
        return

    row = hasil.iloc[index]

    balasan = (
        f"🚗 *{row['Type Kendaraan']}*\n\n"
        f"Jarak Sumbu : {row['JARAK SUMBU']} mm\n"
        f"Panjang     : {row['PALING PANJANG']} mm\n"
        f"Lebar       : {row['PALING LEBAR']} mm\n"
        f"Tinggi      : {row['PALING TINGGI']} mm\n"
        f"JB / JD     : {row['JB']} mm / {row['JD']} mm\n"
        f"JBB / JBI   : {row['JBB']} kg / {row['JBI']} kg\n"
        f"S1-S3       : {row['S.1']} / {row['S.2']} / {row['S.3']} mm\n"
        f"Konf. Sumbu : {row['KONF.SUMBU']} \n"
        f"Berat Kend  : {row['BERAT KENDARAAN']} kg\n"
        f"Orang       : {row['ORANG']}\n"
        f"DaO / DaB   : {row['DaO']} kg / {row['DaB']} kg\n"
        f"MST         : {row['MST']} kg\n"
        f"Ban         : {row['BAN1']} / {row['BAN2']} / {row['BAN3']}\n"
        f"Panjang Bak : {row['P.BAK']} mm\n"
        f"Lebar Bak   : {row['L.BAK']} mm\n"
        f"Tinggi Bak  : {row['T.BAK']} mm"
    )

    await update.message.reply_text(balasan, parse_mode="Markdown")

# =====================
# MAIN
# =====================
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))

    # PRIORITAS ANGKA
    app.add_handler(MessageHandler(filters.Regex(r"^\d+$"), pilih_angka))

    # TEKS BIASA
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, cari))

    print("🤖 Bot Telegram aktif...")
    app.run_polling()

# =====================
# RUN
# =====================
if __name__ == "__main__":
    main()
