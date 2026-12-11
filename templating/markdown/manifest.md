---
title: 🪎 Manifest, My Organizing App
date: 2026-12-04
template: project
keywords: opinions, app design
---
## Manifest
:::details
This is almost facile to say at this point, but tools like Claude Code and Codex have taken the internet by storm. Over the next several years we will begin to see a renaissance in software that is designed with only a handful of individuals in mind for its use.
:::hidden
If you’re like me, you have a wife that loves holiday decor, and doesn’t have a great place to put it. We opted for a nondescript series of boxes: the 27G tubs you can get from Costco or Home Depot. They’re inexpensive, a good size, and stack easily. Unfortunately you can’t see into them to figure out which things are where. We could remedy this with transparent plastic, but that stuff doesn’t take abuse as easily.
:::

Like many other people, I have been caught up in the world of vibe coding, as the large language model transforms our relationship with the computer. My problem didn’t immediately seem to be a software problem, but I was able to address it using software.

:::details
The job-to-be-done is similar to challenges everyone has--solving a problem of medium-level inconvenience. So I kept it simple; I began with a Shortcut on my iPhone.
:::hidden
It was a workflow for scanning a QR code, retrieving the information stored in text, and then looking up the text stored in that QR code in my Apple Notes app. I used this as a basic test to see where I should place the code for easiest scanning, and the number of characters that I needed to encode to have a simple image. It worked fine.
:::

![Shortcuts screenshot](./img/qr-code-first-screen.png "Side-by-side screenshots of the Shortcuts app, displaying the scripted prototype of the application I built")

:::details
After playing around with this for a few months, figuring out what I enjoyed and what I didn't like about the interactions with the tool, I decided to expand the workflow to a full-scale iOS and macOS application.
:::hidden
I learned the iPhone natively reads some forms of NFC tags, which would reduce the number of taps needed to look up information about a box. It would be unobtrusive to stick one of them to the side of a tub, scan it, and see the contents.
:::

:::details
I want to highlight some things I learned as part of the process, which are mostly *not* about iOS and macOS development.
:::hidden
I wanted to build—-as John Gruber puts it-—a [mac-assed Mac app](https://daringfireball.net/linked/2020/03/20/mac-assed-mac-apps), and ChatGPT did pretty good at one-shotting 90% of the Apple Human Interface guidelines for something resembling a native Mac app. As such, I'm going to skip past the programming and prompting stuff. Frankly, it's not too dissimilar from other people who have written about it more effectively, folks like [Dan Romero](https://danromero.org/prompts/) or [Robin Sloan](https://www.robinsloan.com/lab/ask-for-what-you-want/).
:::

:::details
**Access to cognition isn’t enough; you need to go through the hands-on iteration to produce the thing you want to use.**
:::hidden
Agents are pretty good at inferring your intent when building a software platform, but they do not have any hands-on experience manipulating objects (as they do not have hands). As such, anything that crosses into the real world is important to validate for yourself.
:::

:::details
**Reaching for lower-fidelity and easy tools to start is still the best approach.**
:::hidden
You might not have a well-formed picture of the user interactions until you build the simple version of the thing. Working this way forces you to identify what the core feature set is, which you can augment later. In the future, if we start treating software as fully ephemeral (i.e. UI generated on runtime/interaction) this may be less important, but for now it’s still vital.
:::

:::details
**Unbundling the Notes app (or other default applications) will produce thousands of software tools.**
:::hidden
So many people use the default applications on their phones or on their operating systems as a repository for the ephemera which fills a digital life. I've seen people using Apple Notes as a database for music they produced, password manager, or a [CMS/WYSIWYG blog post editor](https://unsung.aresluna.org/if-a-feature-falls-in-a-forest-pt-2/). Especially as we have on-device foundation models, people who are not software experts can easily come up with a bespoke application extension or integration which does exactly the thing that they need done with exactly the workflow that they need. Crucially, I think most of these new tools will not be complex, and will be mostly similar to the existing tools suite, just a separate container for catching the information.
:::

:::details
**Writing code isn't the problem; building the system is.** A lot of the coding that I did resulted in specific chunks of code that would function entirely fine on my system, but would fail if I attempted to deploy it or use it in production.
:::hidden
That's why the moat for a lot of tools like Base44 or Lovable is putting everything together end-to-end for you. If you do want to deploy something by yourself, you probably need to get some documentation on AWS or one of the established platforms, and that's totally fine. But it's likely that anything that you get out of one of these generative AI agents will not work from the very beginning, and if you don't have the baseline computer literacy, then you're going to have a bad time attempting to deploy it.
:::

:::details
**These tools are designed to create disposable software.** That is, software which is a means to an end, which might not even be used more than once.
:::hidden
A one-off script that runs in the background to clean up a directory or some kind of API call to retrieve the data that you need. This is the kind of thing that AI excels at--the simple, straightforward idea that exists in the training data (read; is all over the web as a tutorial or proof-of-concept).
:::
You will be able to compile and run my application on macOS or iPhone [via the repo here](https://github.com/kevinrmccraney/manifest) when I've got it fully tested. It does require an Apple developer account for NFC tag reading.