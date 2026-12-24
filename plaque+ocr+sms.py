import cv2
import numpy as np
from tensorflow.lite.python.interpreter import Interpreter
import pytesseract
from PIL import Image
from collections import Counter
import re  # Ajouté pour utiliser les expressions régulières
import sqlite3
import os
from sms import send_sms
from datetime import datetime

# Configuration initiale
modelpath = 'detect.tflite'
lblpath = 'labelmap.txt'
min_conf = 0.5

# Initialisation de la capture vidéo
cap = cv2.VideoCapture(0)  # Utiliser 0 pour une webcam
interpreter = Interpreter(model_path=modelpath)
interpreter.allocate_tensors()
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

height = input_details[0]['shape'][1]
width = input_details[0]['shape'][2]
float_input = (input_details[0]['dtype'] == np.float32)
input_mean = 127.5
input_std = 127.5

# Lecture des labels
with open(lblpath, 'r') as f:
    labels = [line.strip() for line in f.readlines()]

# Configuration de Pytesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


# Fonction pour filtrer les caractères non désirés
def filtrer_texte(texte):
    pattern = re.compile('[^A-Z0-9]+')
    texte_filtré = pattern.sub('', texte)
    return texte_filtré


# Stocker les lectures de plaques pour analyse
lectures_plaques = []
plaque3 = ""

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Prétraitement de l'image
    image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    image_resized = cv2.resize(image_rgb, (width, height))
    input_data = np.expand_dims(image_resized, axis=0)

    if float_input:
        input_data = (np.float32(input_data) - input_mean) / input_std

    interpreter.set_tensor(input_details[0]['index'], input_data)
    interpreter.invoke()

    boxes = interpreter.get_tensor(output_details[1]['index'])[0]
    classes = interpreter.get_tensor(output_details[3]['index'])[0]
    scores = interpreter.get_tensor(output_details[0]['index'])[0]

    # Traitement des résultats de la détection
    for i in range(len(scores)):
        if (scores[i] > min_conf) and (scores[i] <= 1.0):
            ymin, xmin, ymax, xmax = [int(max(1, box * dim)) for box, dim in
                                      zip(boxes[i], [frame.shape[0], frame.shape[1], frame.shape[0], frame.shape[1]])]

            plaque_image = frame[ymin:ymax, xmin:xmax]
            plaque_image_pil = Image.fromarray(plaque_image)
            texte_plaque = pytesseract.image_to_string(plaque_image_pil, lang='fra').strip()

            # Appliquer le filtrage sur le texte détecté
            texte_plaque_filtré = filtrer_texte(texte_plaque)

            if texte_plaque_filtré:
                lectures_plaques.append(texte_plaque_filtré)

                # Analyser les lectures tous les 5 captures
                if len(lectures_plaques) % 4 == 0:
                    lecture_frequente = Counter(lectures_plaques).most_common(1)[0]
                    print(f"Lecture la plus fréquente : {lecture_frequente[0]} ({lecture_frequente[1]}/4 fois)")
                    lectures_plaques = []  # Réinitialiser pour le prochain ensemble de lectures
                    plaque3 = lecture_frequente[0]
                    print(plaque3)


    def creer_ou_maj_db():
        conn = sqlite3.connect('plaque_email.db')
        c = conn.cursor()

        # Création de la table s'il n'en existe pas déjà une, avec une colonne supplémentaire pour suivre si un email a été envoyé
        c.execute('''CREATE TABLE IF NOT EXISTS utilisateurs
                     (plaque TEXT PRIMARY KEY, email TEXT, email_envoye INTEGER DEFAULT 0)''')

        # Optional test record: never embed real plate numbers or phone numbers.
        demo_plate = os.getenv("DEMO_PLATE", "").strip()
        demo_phone = os.getenv("DEMO_PHONE", "").strip()
        if demo_plate and demo_phone:
            c.execute(
                "INSERT OR IGNORE INTO utilisateurs (plaque, email) VALUES (?, ?)",
                (demo_plate, demo_phone),
            )

        conn.commit()
        conn.close()


    # Assurez-vous d'appeler cette fonction avant d'utiliser la table `utilisateurs` dans votre script

    # Étape 2: Vérification des plaques et envoi de SMS
    def verifier_plaque_et_envoyer_sms(plaque):
        conn = sqlite3.connect('plaque_email.db')
        c = conn.cursor()
        # Vérification de l'existence de la plaque dans la base de données et si un SMS a déjà été envoyé
        c.execute("SELECT email, email_envoye FROM utilisateurs WHERE plaque = ?", (plaque,))
        result = c.fetchone()

        if result:
            numero_destinataire, sms_envoye = result
            if not sms_envoye:

                date_heure_actuelle = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

                # Educational demonstration, not an official traffic notice.
                message = (
                    f"Demo notification ({date_heure_actuelle}): "
                    "a test license plate was detected. No fine is issued."
                )
                if not envoyer_sms(numero_destinataire, message):
                    conn.close()
                    return

                print("Demo SMS sent.")

                c.execute("UPDATE utilisateurs SET email_envoye = 1 WHERE plaque = ?", (plaque,))
                conn.commit()
                c.execute("UPDATE utilisateurs SET email_envoye = 0 WHERE plaque != ?", (plaque,))
                conn.commit()
            else:
                print("Déjà envoyé")
        else:
            print(" ")

        conn.close()


    def envoyer_sms(numero, message):
        return send_sms(numero, message)


    if __name__ == "__main__":
        creer_ou_maj_db()  # Crée la base de données et insère les

        # Exemple de vérification et envoi de SMS pour une plaque détectée
        plaque_detectee = plaque3  # Exemple de plaque détectée
        verifier_plaque_et_envoyer_sms(plaque_detectee)
    # Affichage de l'image
    cv2.imshow('output', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
