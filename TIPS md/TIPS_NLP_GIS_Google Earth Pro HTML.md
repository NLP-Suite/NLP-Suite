---
title: "Google Earth Pro: HTML in descriptions"
---

HTML (**H**yper**T**ext **M**arkup **L**anguage) is the standard markup language used to create webpages, user interfaces, and so on. It can be used to insert images, define text structure, etc. In the NLP Suite, you will most likely see it in the GIS tools, which use HTML to format the descriptions of places in Google Earth Pro.

The following are common text-formatting tags you may use in creating descriptions. To use these tags, simply put the tags around the text you wish to format (replace the word “text” with the text that you want to change).

`<b>text</b>` - **bold**

`<i>text</i>` - *italics*

`<u>text</u>` - underline (a line under the text)

`<br>` - line break (i.e. single space), inserted at the point where `<br>` is placed. For example, `line<br>break` is equivalent to:

line\
break

`<p>` - paragraph (i.e. double space), inserted at the point where `<p>` is placed. For example, `line<p>break` is equivalent to:

line

break

`<a href="http://www.example.com">text</a>` - hyperlink (link URL in the quotes in the first bracket, link text between brackets)

For example, `<a href="https://github.com/NLP-Suite/NLP-Suite">NLP Suite</a>` gives the following result: [NLP Suite](https://github.com/NLP-Suite/NLP-Suite)

In the Google Earth GUI, each place’s description lists its location, date, document and sentence, with each field name in bold italic. The Bold and Italic options of the DESCRIPTION section, like the ICON, NAME and Color options, are not applied yet (#1603).
