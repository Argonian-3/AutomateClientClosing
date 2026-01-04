import pyautogui
import pytesseract
import time
import datetime
from datetime import datetime, timedelta, date
from rapidfuzz import fuzz, process
import re
import sys
finalName=""
currentPage=0
if (len(sys.argv)<3):
	print("What page to start on? (One indexed)")
	currentPage=int(input())-1
	print("At what name should this program stop?")
	finalName=input()
else:
	currentPage=sys.argv[1]
	finalName=sys.argv[2]
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
listGap=20
# should start at chart room
candidates = []
cand_to_date = {}
d = datetime(2016, 1, 1)
while d.year <= date.today().year:
    s = d.strftime("%m/%d/%Y")
    candidates.append(s)
    cand_to_date[s] = d
    d += timedelta(days=1)
    # print("\rPrepopulating dates:"+str(min(float(float(d.year)/float(date.today().year)),1.0))+"                                 ",end="")
print()
def closest_valid_date(raw: str) -> datetime:
    """
    Return the most similar real date (mm/dd/yyyy) to *raw*.
    Uses fuzzy string matching against all dates in the given range.
    """
    global candidates
    global cand_to_date
    best_match, score, _ = process.extractOne(
    raw,
        candidates,
        scorer=fuzz.ratio   # Levenshtein ratio (0–100)
    )
    return cand_to_date[best_match]
def normalizeName(text):
    text=text.strip()
    text=text.replace('!','I')
    text=re.sub(r'[^A-Za-z ]', '', text)
    while text.__contains__('  '):
        text=text.replace('  ',' ')
    return text.lower()
def normalizeDate(text):
    text=text.strip()
    text = re.sub(r'[^0-9/]','',text)
    return text
def active():
    image = pyautogui.screenshot(region=(362,301,50,16))
    dateString = normalizeDate(pytesseract.image_to_string(image,config="--psm 7"))
    if len(dateString)==0:
        log.write(":")
        return False
    if dateString.count('/')==1 or (dateString.count('/')==0 and len(dateString)>0):
        dateObject = closest_valid_date(dateString)
    else:
        try:
            dateObject = datetime.strptime(dateString,"%m/%d/%y")
        except ValueError:
            dateObject = closest_valid_date(dateString)
    print('Date:', dateString,"->",dateObject)
    sixMonthsAgo = datetime.now() - timedelta(days=180)
    result = dateObject >= sixMonthsAgo
    if not result:
        log.write(str(dateObject)+":")
    return result

done = False
seeAllActiveChartsCoords=[300,600]
scrollBarCoords=[665,628]
chartRoomCoords=[200,160]
setInactiveCoords=[950,750]
pyautogui.PAUSE = 0.65
nameIndex = 0
log = open("setInactive.log","w")
print("Open ICANotes Chart Room")
while 80>fuzz.ratio('active charts',normalizeName(pytesseract.image_to_string(pyautogui.screenshot(region=(220,572,94,15)),config="--psm 7"))):
	time.sleep(0.01)
print("Starting")
try:
    while not done:
        while 80>fuzz.ratio('active charts',normalizeName(pytesseract.image_to_string(pyautogui.screenshot(region=(220,572,94,15)),config="--psm 7"))):
            time.sleep(0.01)
        pyautogui.moveTo(seeAllActiveChartsCoords)
        pyautogui.click()
        pyautogui.moveTo(scrollBarCoords)
        if nameIndex>=15:
            print("Next page")
            currentPage=currentPage+1
            log.write(str(currentPage)+"\n")
            nameIndex=0
        for i in range(0,currentPage):
            pyautogui.click()
            time.sleep(0.01)
                
        time.sleep(1/(currentPage+2))
        currentName = normalizeName(pytesseract.image_to_string(pyautogui.screenshot(region=(362,nameIndex*listGap+346,215,18)),config="--psm 7"))
        pyautogui.moveTo(372,nameIndex*listGap+346+10)
        print('Current name:',currentName)
        pyautogui.click()
        time.sleep(0.8)
        if (active()):
            nameIndex=nameIndex+1 # if inactive, name is removed from records, therefore you need to access the same index next time
        else:
            print('Setting inactive')
            pyautogui.moveTo(setInactiveCoords)
            pyautogui.click()
            pyautogui.moveTo(238,400)
            pyautogui.click()
            log.write(currentName+"\n")
        pyautogui.moveTo(chartRoomCoords)
        time.sleep(0.01)
        pyautogui.click()
        if 80<fuzz.ratio(normalizeName(finalName),currentName):
            done=True
except Exception as e:
    print("\a");
    print(e)
print("\a")
log.close()
