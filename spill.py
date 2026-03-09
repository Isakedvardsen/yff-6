import time
import random
import json
import os

HIGHSCORE_FILE = "highscore.json"


# ---------- LAST INN HIGHSCORES ----------
def load_highscores():
    if not os.path.exists(HIGHSCORE_FILE):
        return []
    
    with open(HIGHSCORE_FILE, "r") as file:
        return json.load(file)


# ---------- LAGRE HIGHSCORES ----------
def save_highscores(highscores):
    with open(HIGHSCORE_FILE, "w") as file:
        json.dump(highscores, file, indent=4)


# ---------- VIS TOP 10 ----------
def show_highscores():
    highscores = load_highscores()
    
    print("\n🏆 TOP 10 HIGHSCORES 🏆")
    
    if not highscores:
        print("Ingen highscores enda!")
        return
    
    for i, score in enumerate(highscores[:10], start=1):
        print(f"{i}. {score['name']} - {score['score']} poeng")


# ---------- SJEKK OM NY HIGHSCORE ----------
def check_highscore(player_score):
    highscores = load_highscores()
    
    if len(highscores) < 10 or player_score > highscores[-1]['score']:
        name = input("Ny highscore! Skriv inn navnet ditt: ")
        
        highscores.append({
            "name": name,
            "score": player_score
        })
        
        highscores = sorted(highscores, key=lambda x: x['score'], reverse=True)
        highscores = highscores[:10]
        
        save_highscores(highscores)


# ---------- SELVE SPILLET ----------
def play_game():
    print("\nGjør deg klar...")
    time.sleep(random.randint(2, 5))
    
    print("KLIKK!")
    start = time.time()
    
    input()  # Spilleren trykker Enter
    
    reaction_time = time.time() - start
    score = int(100 - reaction_time * 20)
    
    if score < 0:
        score = 0
        
    print(f"Din reaksjonstid: {reaction_time:.2f} sekunder")
    print(f"Du fikk {score} poeng!")
    
    return score


# ---------- HOVEDPROGRAM ----------
def main():
    show_highscores()
    input("\nTrykk Enter for å starte spillet...")
    
    player_score = play_game()
    check_highscore(player_score)
    
    print("\nOppdatert highscoreliste:")
    show_highscores()


if __name__ == "__main__":
    main()