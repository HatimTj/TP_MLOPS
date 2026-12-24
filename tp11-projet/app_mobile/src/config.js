// Adresse et cle de l'API : le seul fichier qui change selon l'endroit ou tourne l'application.
//   navigateur du poste (npm run web) : http://localhost:8000
//   emulateur Android                 : http://10.0.2.2:8000
//   telephone sur le meme wifi        : http://IP_DU_POSTE:8000
// Demo sur telephone (Expo Go) : adresse IP du poste, relevee a l'etape 3.
// Elle marche aussi pour la page web du poste (l'origine autorisee reste localhost:8081).
export const API = { url: 'http://172.22.50.55:8000', cle: 'cle-app-mobile-tp11' };
