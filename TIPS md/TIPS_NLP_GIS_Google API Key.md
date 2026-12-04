---
title: "GIS_Google API Key"
---

# Google API Key

## API: What is it?

API (or Application Programming Interface) <mark>is a software intermediary that allows two applications to talk to each other. Each time you use an app like Facebook, send an instant message, or check the weather on your phone, you’re using an API.</mark>

## _Google API_

Google requires an API key to geocode with Google and to map with Google Maps. You do not need one to use the NLP Suite’s GIS tools: without a key, locations are geocoded with Nominatim and mapped with Python folium (pin map and heatmap, the default).

## _How do you get a Google API key?_

This process involves rectifying the API settings, enabling the APIs, obtaining API keys, and adding billing information.

_Rectifying API settings so heatmap displays correctly_

Follow the subsequent steps:

1. Head to https://cloud.google.com/maps-platform/ and click Get Started.

2. As long as you are signed in on your Google Account, you should be greeted with Fig. 1 (below). Choose your _Country_, agree to the _Terms of Service_ and click _AGREE AND CONTINUE_

![](media/TIPS_NLP_GIS_Google_API_Key/0002-00.png)

3. Now you should see the screen as seen in Fig. 2 (below)

![](media/TIPS_NLP_GIS_Google_API_Key/0002-02.png)

4. Click on _CREATE PROJECT_ (in blue on the right-hand side).

5. The page should load and show you Fig. 3 (below); now, choose a Project name and click the blue button _CREATE._

![](media/TIPS_NLP_GIS_Google_API_Key/0003-00.png)

6. After clicking _CREATE_, you will come to this page (Figure 4, below)

![](media/TIPS_NLP_GIS_Google_API_Key/0003-02.png)

7. Now follow the steps below to enable APIs

_Enabling APIs_ We need to enable the following APIs: Maps JavaScript API and Geocoding API

## Geocoding API

1. Click on the Geocoding API (should be found at the bottom of the page we left off on in Figure 4). The API is circled in red in Figure 5 below.

![](media/TIPS_NLP_GIS_Google_API_Key/0004-03.png)

2. It should bring you to this page. Click on the blue “Enable” button.

![](media/TIPS_NLP_GIS_Google_API_Key/0004-04.png)

3. Once enabled, the Geocoding API metrics page will show.

![](media/TIPS_NLP_GIS_Google_API_Key/0005-01.png)

4. Now, we will move on to enabling the Maps JavaScript API.

## Maps JavaScript API

1. Click on the APIs feature on the left-hand tool bar. It is circled in the above figure in red.

2. It will show you a list of additional APIs in the Google Maps Platform.

![](media/TIPS_NLP_GIS_Google_API_Key/0005-06.png)

3. Click on “Maps JavaScript API” (circled in red in the above figure). It should bring you to this page as seen in the figure below. Click on the blue “Enable” button.

![](media/TIPS_NLP_GIS_Google_API_Key/0006-01.png)

4. Once enabled, the Maps JavaScript API metrics page will show. Now, we will move on to obtaining the API keys for both APIs we just enabled.

![](media/TIPS_NLP_GIS_Google_API_Key/0006-03.png)

## _Obtaining API keys_

In order to run the Google Maps feature in GIS_main GUI in NLP Suite, we need to have the API keys for both the Maps JavaScript API and the Geocoding API that we just enabled. Follow these steps to obtain these API keys.

1. Starting from the same page we just left off on, click on the “Credentials” tab on the left-hand tool bar. It is circled in red in the above figure for reference.

2. It should bring you to this page. Click on “Credentials in APIs & Services.”

![](media/TIPS_NLP_GIS_Google_API_Key/0007-04.png)

3. In the Credentials in APIs & Services page, Click on the +CREATE CREDENTIALS seen at the top of the page. A dropdown menu should appear. Click on the “API key” option.

![](media/TIPS_NLP_GIS_Google_API_Key/0007-06.png)

4. This pop-up should appear. But don’t get too excited yet, first we must restrict the key to the two APIs we need. Click on “Restrict Key.”

![](media/TIPS_NLP_GIS_Google_API_Key/0008-01.png)

5. It should take you to this page. Click the circle next to “Restrict key,” then open up the “Select APIs” dropdown menu…

![](media/TIPS_NLP_GIS_Google_API_Key/0008-03.png)

6. And select the checkboxes for Geocoding API and Maps JavaScript API. Click OK and then SAVE at the bottom.

![](media/TIPS_NLP_GIS_Google_API_Key/0009-01.png)

7. Congrats!! Your API key should be enabled. You can copy it by clicking on this icon here.

![](media/TIPS_NLP_GIS_Google_API_Key/0009-03.png)

8. Now, in the GIS GUI, select Google as the geocoder or Google Maps as the map package. The NLP Suite asks for the key in a popup (once for the Google geocoder, once for Google Maps; the key you just made works for both) and saves it, so it is read automatically next time. To view or change a saved key, choose Google Maps or Google geocoding next to View Google API key and click the button beside it.

_Adding Billing information so heatmap displays correctly_

The last step for completing this process is inputting your Billing information into Google. While this step is not mandatory, it is recommended. Google offers you a free trial for 90 days and at the end of which, you are manually supposed to upgrade to a premium plan. While fulfilling this billing information process (and starting your 90 days trial plan), you will be charged a small nominal amount to check if you have inputted a valid card and to confirm that you are not a robot. This amount is refunded within 72 hours to your card.
## Steps to complete Billing information:

1. At the top of your Google Cloud Console page, there should be a bar that looks like this. Click on the blue ACTIVATE button.

![](media/TIPS_NLP_GIS_Google_API_Key/0010-06.png)

2. It should bring you to the billing page (shown below). Follow the steps and your billing account should be set up! As it states on the right-hand side, your card won’t be charged after the free trial period is over.

![](media/TIPS_NLP_GIS_Google_API_Key/0011-00.png)

![](media/TIPS_NLP_GIS_Google_API_Key/0011-01.png)

## Further readings: More TIPS files

- TIPS_NLP_GIS_Google Earth Pro.pdf
- TIPS_NLP_Things to do with words NLP approach.pdf
