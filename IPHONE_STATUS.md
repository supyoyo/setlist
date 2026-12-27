# iPhone app: where it stands
Updated December 27, 2026.

## Works
- The app and widgets build for the simulator on Xcode 27.
- The picture tests pass (4 of 4).
- It looks right in small and medium, light, dark and tinted. Pictures from the last run are on the `iphone-app-pictures` branch.
- Apple setup is done: the app record and the four GitHub secrets exist. Nothing has been sent to TestFlight (`ios/RELEASE` is 0).

## Broken: fix first
**The widget crashes on the Home Screen.** Both GitHub runs stopped in `HomeScreenTests` with "Critical process SetlistWidget crashed". The same views draw fine inside the app, so the fault is in the widget process. The crash log has not been read. Next:
1. Run the SetlistWidget scheme in Xcode, or open the crash log, and read the real reason before changing anything.
2. If the log is not clear, start with only version A in the bundle, then add D, B and C one at a time. Guesses, not yet checked:
   - too little memory for a widget: version C has 30 timer layers, each with a mask
   - the simulator build is unsigned (`CODE_SIGNING_ALLOWED=NO`)
   - one of the 47 fonts fails to load in the widget

**The label's print is missing in some pictures.** The medium pictures of C (light and dark) show a plain label; the small one shows the print. Check whether there can be an empty moment, because it would look like a flicker.

## Not tested yet
- The "builds for a real iPhone" step: the crash stops the job before it.
- Anything on a real iPhone: smoothness, battery, Always On, StandBy, tinted and clear Home Screens, restart, the tap turn.

## Then
1. Run it on the owner's iPhone from Xcode and compare A to D.
2. When all four behave, ask the owner before sending a TestFlight build.
3. One-week test. How to judge it: `plan/design-round2.md` on the `work` branch. The wider plan: `plan/ios.md` and `plan/ios-round2.md` there.
