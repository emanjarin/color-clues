# Color Clues

**Point your phone at something and see the colors you mix up.** Color Clues is a camera app for people with color blindness. Pick a color and everything else turns gray, while that color gets bright moving stripes you can see whatever your color vision.

**[Open the app](https://emanjarin.github.io/color-clues/)** · **[Download for Android](https://github.com/emanjarin/color-clues/releases/latest)** · [Versió en català](README.ca.md)

![Home, mix-up test, result, highlighting red, and color name](docs/screens.png)

*Example screens from a simulated run, with a drawn picture in place of the camera.*

- **Highlight a color.** Up to four buttons, chosen from twelve colors. Red and Green by default.
- **Name a color.** Aim the circle and read the name: "Dark green", or "Dark blue or violet" when it is a close call.
- **Find your mix-ups.** A 2 to 3 minute tapping test shows what you miss, suggests buttons and estimates the type: deutan, protan or tritan.
- **Fix light.** Tap something white to remove the yellow or blue tint of a lamp or a shadow.
- **English, Catalan, Spanish and French**, following the phone's language.
- **Private.** No account, no ads, no tracking. Pictures never leave the phone.

> **Not a medical device.** The test has only been checked with simulated vision, not yet with a group of real people. It can't diagnose anything. An eye doctor can.

## Contents

1. [Install](#install)
2. [Use](#use)
3. [How it recognizes colors](#how-it-recognizes-colors)
4. [How the test works](#how-the-test-works)
5. [What has been checked, and what has not](#what-has-been-checked-and-what-has-not)
6. [Help check the test](#help-check-the-test)
7. [Privacy](#privacy)
8. [Development](#development)
9. [Publish your own copy](#publish-your-own-copy)
10. [References](#references)
11. [Credits and license](#credits-and-license)

## Install

### iPhone and iPad

Color Clues is a web app on iOS. There is no App Store version.

1. Open <https://emanjarin.github.io/color-clues/> in **Safari**.
2. Tap **Share**, then **Add to Home Screen**.
3. Open it from the new icon and allow the camera.

After the first visit it also works offline. It needs a recent iOS; 15.5 or later is a sensible minimum, because of the web features used.

### Android

Either open <https://emanjarin.github.io/color-clues/> in Chrome and choose **Install app**, or download the APK from the [latest release](https://github.com/emanjarin/color-clues/releases/latest) and open it. Android asks for permission to install apps from outside Google Play. It needs Android 6 or later with an up-to-date WebView.

When it asks for the camera, choose **While using the app**.

## Use

| You want to | Do this |
|---|---|
| Find a color | Tap its button. Stripes mark it; the rest is gray |
| Catch more, or fewer, shades | Move the slider toward **Broad** or **Strict** |
| Know what a color is | Tap **Color name** and aim the circle |
| Look calmly | Tap the picture to freeze it, tap again to resume |
| Correct a yellow or blue light | Tap **Fix light**, then something white |
| Change the buttons or take the test | Tap **Customize** |

If the chosen color is nowhere in the picture, the app says so ("No red in view").

The middle of the slider is deliberately strict: Red leaves out pink, brown and orange. Green means *every* green, from lime to olive to dark green.

## How it recognizes colors

The first prototype used fixed limits on hue and saturation. It found pure greens and missed most real ones: olive, army, sage, lime and foliage. Turning up the sensitivity only brought in wrong colors.

The current version asks a different question: **what would most people call this color?**

1. **Learning the names.** Randall Munroe's color survey asked volunteers to name colors on their screens [1]. From 3.4 million answers, `tools/survey.py` keeps the 1.74 million it can assign to 15 groups: the twelve buttons plus white, black and beige. Only answers from people who said they were not color-blind train the model.
2. **A table of chances.** For each of 32 × 32 × 32 colors, `assets/colors.bin` stores how likely each name is. The same idea, learning color names from many real examples instead of fixing borders by hand, is described in [2].
3. **A score per button.** A pixel's score is the chance of the chosen color divided by that chance plus its strongest rival's. Some rivals weigh more or less, set with test photos: for example, people call many dark teals "green". Nearly gray pixels are left out, using OKLab chroma [3].
4. **Whole objects.** The graphics chip scores the picture at half size, and each spot then follows the majority around it. This fills gaps and removes false edges.

**Color name** averages the pixels in the circle, takes the most likely name and adds "dark" or "light" from the OKLab lightness. If the second name has more than 60 % of the first one's chance, it shows both.

**Automatic light correction** was tried and left out, because it made results worse on the test photos. Tapping white helped on one of the two cameras tested, so it is a button and not a default.

## How the test works

Each screen shows nine tiles, and one has a different color. You tap it, or tap "I can't tell". Tiles differ in brightness at random, so that brightness doesn't give the answer away. Cambridge researchers introduced that kind of luminance noise for computer tests of color vision [4].

The test mixes two sets of questions, about 30 in all.

### 1. Which colors do you mix up?

Five everyday pairs: pink/gray, violet/blue, green/brown, lime/yellow and red/green. Each starts at a medium difference. If you see it, it is asked again to make sure. If you miss it, the full difference is shown until two answers agree. One lucky or careless tap never decides.

The pairs you miss become the suggested buttons, and the result shows you those tiles with stripes on the odd one.

### 2. Which type is it?

Color vision uses three kinds of cone cells. When one works differently, some colors become hard to tell apart:

| Type | Cones affected | Typical mix-ups |
|---|---|---|
| **Deutan** | Green-sensing (M) | Greens, browns and reds; pink and gray |
| **Protan** | Red-sensing (L) | The same family, and reds look darker |
| **Tritan** | Blue-sensing (S) | Blue and green; yellow and pink. Rarely inherited |

Red–green deficiency affects about 8 % of men and 0.4 % of women of European descent, and 4 to 6.5 % of men of Chinese and Japanese descent [5].

For each type there is a *confusion line*: a direction in color space along which colors look the same to someone who lacks that cone. The test starts from gray and moves along each line. If one line needs a much stronger color than the others, that points to the type. This is the principle of the Cambridge Colour Test [4], and the app uses the confusion points published in that paper:

| Line | CIE 1931 x, y | CIE 1976 u′, v′ |
|---|---|---|
| Protan | 0.747, 0.253 | 0.658, 0.501 |
| Deutan | 1.40, −0.40 | −1.217, 0.783 |
| Tritan | 0.171, 0 | 0.257, 0 |

After every answer the app updates its estimate of the weakest color you can see and asks the next question near it. That Bayesian approach follows QUEST [6].

**Reading the result.** "Strong" means a visible step above 0.1 in u′v′, "moderate" above 0.055 and "mild" below that. Red–green results start at 0.03 and tritan at 0.045. These borders are the author's approximations. In the Cambridge test, young adults with normal vision stay at or below 0.01, 0.01 and 0.015 on the three lines [7], but that test uses a calibrated screen and different figures, so its norms can't be copied to a phone.

If protan and deutan are too close to call, the app says "red–green" and does not guess.

### 3. Are these real answers?

- **Easy questions.** Several show dark blue against light yellow, which people with any type should see. Missing two or more cancels the result.
- **Too fast.** A tap within half a second doesn't count, and the app says so.
- **Same spot.** Tapping mostly the same tile when wrong cancels the result.
- **Stuck.** After 15 seconds the app reminds you that "I can't tell" is a useful answer.

When a result is cancelled the app explains why and offers another try.

## What has been checked, and what has not

### Finding colors

24 colored pencils, named by one volunteer with normal color vision. Slider in the middle. "Wrong" counts samples of other colors that were marked by mistake. Pencils the volunteer's name left ambiguous for a button are not counted.

| Button | Six photos, found | Six photos, wrong | One live video frame, found | Wrong |
|---|---|---|---|---|
| Red | 10 of 12 | 0 of 132 | 2 of 2 | 0 of 22 |
| Green | 17 of 18 | 0 of 120 | 3 of 3 | 0 of 20 |
| Violet | 10 of 12 | 0 of 132 | 2 of 2 | 0 of 22 |
| Brown | 10 of 12 | 0 of 126 | 2 of 2 | 0 of 21 |
| Pink | 12 of 12 | 7 of 132 | 2 of 2 | 0 of 22 |
| Blue | 19 of 24 | 6 of 120 | 3 of 4 | 1 of 20 |

On the same video frame, the prototype marked a pink and two brown pencils as red.

Keep in mind:

- The photos were also used to adjust the app. Red, Green and Pink were not adjusted with the video frame; Violet, Blue and Brown were.
- One set of pencils, one volunteer and mostly one phone is a small sample.
- Weak points: very dull olive, dark red in shade, and the Gray, Orange and Lime buttons. Artificial light has not been measured.

### The test

100 simulated people per row took the whole test in the real app. Vision was simulated with the matrices of Machado, Oliveira and Fernandes [8], plus some noise and careless taps. The matrices for mild forms are approximate.

| Simulated person | Result |
|---|---|
| Normal vision | 98 no clear sign, 2 cancelled |
| Deutan, strong | 99 deutan, 1 cancelled |
| Protan, strong | 99 protan, 1 "red–green" |
| Deutan, medium | 38 deutan, 58 "red–green", 3 no clear sign, **1 protan** |
| Protan, medium | 34 protan, 58 "red–green", 1 no clear sign, **7 deutan** |
| Deutan or protan, mild (200) | 191 **no clear sign** |
| Tritan | 92 tritan, 8 no clear sign |
| Random taps, always the same tile, or only "I can't tell" (300) | 300 cancelled |

So: strong forms are told apart, medium ones are often left as "red–green", and **mild ones are usually missed**.

A simulation checks that the logic holds together. It does not prove that the test works on people. Screens are not calibrated, and brightness, night modes, screen filters and tinted glasses all change the colors.

### Devices

| | Checked |
|---|---|
| Android, one phone | Camera, orientation, about 60 frames per second, leaving and returning. Done with earlier builds |
| iPhone | **Not yet on a real one.** Screens, languages and highlighting were tested in WebKit, the engine Safari uses, with a drawn picture in place of the camera |

## Help check the test

The most useful contribution is a result from someone whose color vision is already known.

1. Turn the brightness up. Turn off Night Light, Night Shift, True Tone and any color filter.
2. Sit away from direct sun and take off tinted glasses.
3. Take the test **twice** and note both results.
4. Open an issue with the phone model, both results and how the vision is known: never tested, a screening plate test, or a clinical exam.

Please leave out names and anything else that identifies a person. Results from people with **normal** vision matter just as much: if they get a type, the limits are too strict.

Before anyone relies on it, the test should be compared with a clinical reference such as an anomaloscope in a reasonable number of people. A clinical overview of color vision deficiency and its testing is given in [9].

## Privacy

- The camera picture is processed on the phone and is never saved or sent.
- Your buttons and slider position are stored on the phone. Test answers are not stored.
- The Android app has no internet permission.
- The web version downloads its own files from the site that hosts it, which can see the visit, as with any website.

## Development

No frameworks and no build step for the web app: it is the `assets/` folder.

```
assets/             the whole app, also the website
  index.html  app.css  app.js
  i18n.js           every text, in four languages
  colors.bin        chances of each color name
src/                Android wrapper (one Java file around a WebView)
build.sh            builds the APK without Gradle
tools/              color model, measurements, test geometry
test/               browser checks and simulated people
```

**Run it on a computer**

```sh
python3 -m http.server 8000 -d assets      # then open http://localhost:8000
```

Browsers only allow the camera on `localhost` or HTTPS.

**Build the Android app** (Ubuntu)

```sh
sudo apt install adb aapt apksigner zipalign dalvik-exchange android-sdk-platform-23 openjdk-21-jdk-headless
echo 'choose-a-password' > key.pass         # first time only
./build.sh                                  # build/ColorClues.apk
./build.sh install                          # debug build on a USB phone
```

The first build creates the signing key `key.jks`. Keep it and `key.pass` safe and out of the repository: Android only accepts updates signed with the same key.

**Checks**

```sh
python3 -m venv .venv && .venv/bin/pip install playwright numpy pillow scipy && .venv/bin/playwright install webkit
.venv/bin/python test/people.py 40          # simulated people take the test (needs Chrome)
.venv/bin/python test/langs.py webkit       # every language on every screen, iPhone engine
.venv/bin/python test/langs.py chromium
.venv/bin/python test/names.py              # names given to each pencil
python3 tools/axes.py                       # confusion lines on a normal screen
```

The photos behind `tools/bench.py`, `tools/video.py` and `test/light.py` are not in the repository.

**Rebuild the color model**

```sh
mkdir -p data/raw && curl -o data/raw/colorsurvey.tar.gz https://xkcd.com/color/colorsurvey.tar.gz
tar xzf data/raw/colorsurvey.tar.gz -C data/raw mainsurvey_sqldump.txt
python3 tools/survey.py && python3 tools/export.py
```

**Add a language.** Copy one block in `assets/i18n.js`, translate it and add its two-letter code. `test/langs.py` reports missing texts and labels that don't fit.

## Publish your own copy

1. Create an empty repository on GitHub and push this one to its `main` branch.
2. In **Settings > Pages**, set **Source** to **GitHub Actions**.
3. In the **Actions** tab, run **Publish web app** if it hasn't run yet. From then on every change to `assets/` is published.
4. The address is `https://YOUR-USER.github.io/YOUR-REPOSITORY/`. That is the link for iPhone.
5. For Android, create a **Release** and attach the APK.

GitHub Pages sites are public. On a free account the repository must be public too.

## References

1. Munroe, R. (2010). *Color Survey Results*. xkcd. <https://blog.xkcd.com/2010/05/03/color-survey-results/>
2. van de Weijer, J., Schmid, C., Verbeek, J., & Larlus, D. (2009). Learning color names for real-world applications. *IEEE Transactions on Image Processing*, 18(7), 1512–1523. <https://doi.org/10.1109/TIP.2009.2019809>
3. Ottosson, B. (2020). *A perceptual color space for image processing* (OKLab). <https://bottosson.github.io/posts/oklab/>
4. Regan, B. C., Reffin, J. P., & Mollon, J. D. (1994). Luminance noise and the rapid determination of discrimination ellipses in colour deficiency. *Vision Research*, 34(10), 1279–1299. <https://doi.org/10.1016/0042-6989(94)90203-8>
5. Birch, J. (2012). Worldwide prevalence of red-green color deficiency. *Journal of the Optical Society of America A*, 29(3), 313–320. <https://doi.org/10.1364/JOSAA.29.000313>
6. Watson, A. B., & Pelli, D. G. (1983). QUEST: A Bayesian adaptive psychometric method. *Perception & Psychophysics*, 33(2), 113–120. <https://doi.org/10.3758/BF03202828>
7. Paramei, G. V., & Oakley, B. (2014). Variation of color discrimination across the life span. *Journal of the Optical Society of America A*, 31(4), A375–A384. <https://doi.org/10.1364/JOSAA.31.00A375>
8. Machado, G. M., Oliveira, M. M., & Fernandes, L. A. F. (2009). A physiologically-based model for simulation of color vision deficiency. *IEEE Transactions on Visualization and Computer Graphics*, 15(6), 1291–1298. <https://doi.org/10.1109/TVCG.2009.113>
9. Simunovic, M. P. (2010). Colour vision deficiency. *Eye*, 24(5), 747–755. <https://doi.org/10.1038/eye.2009.251>

Color Clues borrows ideas from these works. Their authors have not reviewed or endorsed it, and it is not the Cambridge Colour Test.

## Credits and license

The color names come from the xkcd color survey by Randall Munroe and its volunteers.

Color Clues is released under the [MIT License](LICENSE): you may use, change and share it, as long as you keep the copyright notice.
