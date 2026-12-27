# Getting Setlist onto your iPhone

You do this once, in a web browser. No Xcode. Do not paste any of these values into a chat, an issue or a file: they go only on GitHub's secrets page.

## 1. Register the two names
1. Open https://developer.apple.com/account/resources/identifiers/list and press **+**.
2. Choose **App IDs**, then **App**. Description: `Setlist`. Bundle ID, Explicit: `com.supyoyo.setlist`. Leave every capability unticked. Register.
3. Repeat. Description: `Setlist widget`. Bundle ID: `com.supyoyo.setlist.widget`.

## 2. Create the app
1. Open https://appstoreconnect.apple.com/apps. If Apple shows an agreement, accept it if you are happy with it.
2. Press **+**, then **New App**. Platform **iOS**, your language, bundle ID `com.supyoyo.setlist`, SKU `setlist`, **Full Access**.
3. Apple needs a name nobody else uses, so plain "Setlist" may be refused. Any variation works. The name under the icon stays Setlist.

## 3. Create the key
1. Open https://appstoreconnect.apple.com/access/integrations/api. If asked, press **Request Access** first.
2. Under **Team Keys**, press **+** or **Generate API Key**. Name: `GitHub`. Access: **Admin**. Apple lets only Admin keys sign apps this way.
3. Download the key, a file ending in `.p8`. Apple offers the download once, so keep the file somewhere safe.

This key can act for your whole Apple developer account. If it ever leaks, press **Revoke** on the same page.

## 4. Give GitHub four values
Open https://github.com/supyoyo/setlist/settings/secrets/actions and press **New repository secret** for each. Type the names exactly.

| Name | Value | Where it is |
|---|---|---|
| `APPLE_TEAM_ID` | 10 letters and numbers | https://developer.apple.com/account, under Membership details |
| `ASC_KEY_ID` | 10 letters and numbers | Beside the key you made |
| `ASC_ISSUER_ID` | A long code with dashes | Above the list of keys |
| `ASC_KEY_P8` | The whole text of the `.p8` file | Open it in TextEdit. Include the BEGIN and END lines |

## 5. Send a build
On the `iphone-app` branch, open `ios/RELEASE`, raise the number by one, and commit to that same branch. That is the only thing that sends a build. If a value is missing, the job stops and names it.

The number `0` has never sent anything. Raise it again for each new build.

## 6. Install it
1. In App Store Connect, open the app, then **TestFlight**. Beside **Internal Testing**, press **+**, name the group, and add yourself.
2. Install **TestFlight** from the App Store on your iPhone and accept the invitation.
3. Open Setlist once, then follow its steps to add the four widgets.

Builds stop working after 90 days. This job marks its builds for internal testers only, so they cannot be sent to friends. That setting changes when the app is ready for them.
