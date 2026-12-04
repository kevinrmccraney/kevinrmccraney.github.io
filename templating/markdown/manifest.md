---
title: 🪎 Manifest, My Organizing App
date: 2026-12-04
template: project
keywords: opinions, app design
---
## Manifest
<details>If you’re like me, you have a wife that loves holiday decor, and doesn’t have a great place to put it. We opted for a nondescript series of boxes: the 27G tubs you can get from Costco or Home Depot. They’re inexpensive, a good size, and stack easily. Unfortunately you can’t see into them to figure out which things are where. We could remedy this with transparent plastic, but that stuff doesn’t take abuse as easily.

<summary>Like many other people, I have been caught up in the world of vibe coding, as the large language model transforms our relationship with the computer. My problem didn’t immediately seem to be a software problem, but I was able to address it using software.</summary></details>

<details><summary>The job-to-be-done is similar to challenges everyone has--solving a problem of medium-level inconvenience. So I kept it simple; I began with a Shortcut on my iPhone.</summary> 

It was a workflow for scanning a QR code, retrieving the information stored in text, and then looking up the text stored in that QR code in my Apple Notes app. I used this as a basic test to see where I should place the code for easiest scanning, and the number of characters that I needed to encode to have a simple image. It worked fine.</details>


<details><summary>After playing around with this for a few months, figuring out what I enjoyed and what I didn't like about the interactions with the tool, I decided to expand the workflow to a full-scale iOS and macOS application.</summary>

I learned the iPhone natively reads some forms of NFC tags, which would reduce the number of taps needed to look up information about a box. It would be unobtrusive to stick one of them to the side of a tub, scan it, and see the contents.</details>


<details><summary>I want to highlight some things I learned as part of the process, which are mostly *not* about iOS and macOS development.</summary>

I wanted to build—-as John Gruber puts it-—a [mac-assed Mac app](https://daringfireball.net/linked/2020/03/20/mac-assed-mac-apps), and ChatGPT did pretty good at one-shotting 90% of the Apple Human Interface guidelines for something resembling a native Mac app. As such, I'm going to skip past the programming and prompting stuff. Frankly, it's not too dissimilar from other people who have written about it more effectively, folks like [Dan Romero](https://danromero.org/prompts/) or [Robin Sloan](https://www.robinsloan.com/lab/ask-for-what-you-want/).</details>

<details><summary>**Access to cognition isn’t enough; you need to go through the hands-on iteration to produce the thing you want to use.**</summary> Agents are pretty good at inferring your intent when building a software platform, but they do not have any hands-on experience manipulating objects (as they do not have hands). As such, anything that crosses into the real world is important to validate for yourself.</details>

<details><summary>**Reaching for lower-fidelity and easy tools to start is still the best approach.**</summary> You might not have a well-formed picture of the user interactions until you build the simple version of the thing. Working this way forces you to identify what the core feature set is, which you can augment later. In the future, if we start treating software as fully ephemeral (i.e. UI generated on runtime/interaction) this may be less important, but for now it’s still vital.</details>

<details><summary>**Unbundling the Notes app (or other default applications) will produce thousands of software tools.**</summary> So many people use the default applications on their phones or on their operating systems as a repository for the ephemera which fills a digital life. I've seen people using Apple Notes as a database for music they produced, password manager, or a [CMS/WYSIWYG blog post editor](https://unsung.aresluna.org/if-a-feature-falls-in-a-forest-pt-2/). Especially as we have on-device foundation models, people who are not software experts can easily come up with a bespoke application extension or integration which does exactly the thing that they need done with exactly the workflow that they need. Crucially, I think most of these new tools will not be complex, and will be mostly similar to the existing tools suite, just a separate container for catching the information.</details> 
You will be able to compile and run my application on macOS or iPhone [via the repo here](https://github.com/kevinrmccraney/manifest) when I've got it fully tested. It does require an Apple developer account for NFC tag reading.