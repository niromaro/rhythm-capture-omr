# העלאת שרת קריאת התמונות ל־Google Cloud Run

<div dir="rtl">

המדריך מעלה את השרת שקורא צילומי תווים עבור Rhythm Capture.
הכול נעשה בדפדפן, בלי שורת פקודה. שמות הכפתורים באנגלית, כמו שהם מופיעים במסך של Google.
אם כפתור נראה מעט אחרת, צלם מסך ושלח לקלוד.

## שלב 1: פתיחת הפרויקט

1. כנס ל־
   `https://console.cloud.google.com`
2. בראש המסך, משמאל, לחץ על שם הפרויקט ובחר את הפרויקט שבו רץ ממיר ה־PDF,
   `pdf2xml`.
   כך הכול באותו חשבון תשלום ובאותה התראת תקציב.

## שלב 2: התראת תקציב

אם כבר יצרת התראה לממיר ה־PDF, היא מכסה גם את השרת הזה, ואפשר לדלג.
אחרת: בתפריט Billing, ואז Budgets & alerts, ואז Create budget, וסכום של 5 דולר לחודש.

## שלב 3: יצירת השירות

השירות כבר קיים. לעדכון שלו ראו "עדכונים בהמשך". השלבים כאן הם להקמה מאפס, עם חיבור GitHub.

1. בחיפוש למעלה כתוב
   `Cloud Run`
   ופתח אותו.
2. לחץ Deploy container ואז Service.
3. בחר Continuously deploy from a repository, ולחץ Set up with Cloud Build.
4. בחר את הריפו
   `niromaro/rhythm-capture-omr`
   ואת הענף
   `^main$`
   אם הריפו לא מופיע ברשימה, לחץ Manage connected repositories והוסף אותו.
5. ב־Build type בחר Dockerfile, והשאר את הנתיב
   `/Dockerfile`
6. שם השירות:
   `rhythm-capture-omr`
   אזור (Region):
   `europe-west1`
7. Authentication: בחר Allow public access. האתר פונה לשירות בלי סיסמה.
8. פתח את Container(s), Volumes, Networking, Security והגדר:
   - Memory: `2 GiB`
   - CPU: `2`
   - Request timeout: `180`
   - Maximum concurrent requests per instance: `1`
9. ב־Revision scaling: מינימום `0`, מקסימום `1`.
10. לחץ Create. הבנייה הראשונה לוקחת כ־10 דקות, כי היא מורידה את המנוע.

## שלב 4: בדיקה

1. בראש דף השירות מופיעה כתובת שמסתיימת ב־
   `run.app`
2. פתח אותה בדפדפן. אמורה להופיע שורה עם
   `"status":"ok"`
   הפתיחה הראשונה יכולה לקחת חצי דקה.
3. שלח את הכתובת לקלוד, כדי לחבר אותה ל־Rhythm Capture.

## עדכונים בהמשך

שינוי שנכנס לענף `main` לא עולה לשירות לבד. כדי לעדכן:

1. כנס ל־
   `https://console.cloud.google.com`
2. בחר את הפרויקט של
   `pdf2xml`
3. למעלה מימין לחץ על הסמל
   `>_`
   של Cloud Shell.
4. הדבק את הפקודה ולחץ Enter. אם התיקייה לא קיימת, הרץ קודם:
   `git clone https://github.com/niromaro/rhythm-capture-omr`

```
cd ~/rhythm-capture-omr && git pull && gcloud run deploy rhythm-capture-omr --source . --region europe-west1 --allow-unauthenticated --memory 2Gi --cpu 2 --timeout 180 --concurrency 1 --min-instances 0 --max-instances 1 --quiet
```

## איך זה הועלה בפועל, 4 בדצמבר 2026

השירות הועלה מ־Cloud Shell בפרויקט My First Project, אותו פרויקט של pdf2xml, בלי חיבור GitHub.
השלבים 3 ו־4 למעלה מתארים הקמה מאפס, ואין צורך לחזור עליהם.

## עלות

משלמים רק בזמן שמישהו קורא צילום. המכסה החינמית של Cloud Run מספיקה לבערך 3,000 שניות עיבוד ביום
בשרת של 2 CPU ו־2 GiB. קריאה של עמוד לוקחת בערך 10 שניות.

השרת עוצר לבד כשמגיעים ל־2,500 שניות ביום, ומגביל כל גולש ל־40 קריאות ביום.
מעבר לזה הגולש מקבל הודעה לנסות שוב מחר.

מה שלא מכוסה במכסה: שמירת גרסאות השירות (Artifact Registry) עולה סנטים בודדים בחודש.
Google לא מציעים עצירה מוחלטת של חיובים, ולכן התראת התקציב חשובה. המחירים נקבעים ע"י Google ועשויים להשתנות.

</div>
