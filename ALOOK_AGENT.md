# LessonForge teacher review

Connect a supported local agent to your Alook room. Give it access to this
project directory and ask it to review a generated lesson.

1. Run `python3 lessonforge.py review LESSON_ID` in the project directory.
2. Share the resulting lesson, source and answer rationales in the room.
3. Create a decision card asking the teacher to approve the exact lesson
   identified by its digest. Wait for an explicit human decision.
4. On approval, run the command printed in the review output, substituting the
   teacher's name. The command records the approval and exports an HTML file
   under `.lessonforge/`.
5. Create an Alook Page from the approved lesson and share it in the room.
   If declined, leave the lesson unapproved and request a new build.

The app does not connect directly to Alook or verify Alook identities. The
connected agent and teacher perform this handoff in the room. Never approve
on the teacher's behalf.
