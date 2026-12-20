/* Edit only this file. One object per scene. theme: 'jlab' | 'roza' | 'ref'.
   title: words separated by spaces, they appear one by one. hl: indexes of words in accent color.
   card.type: none | big | stat | chat | notify | form | prompt | tiles | strike | profile
   Sample below = JLab services (test text, no prices). */
window.VIDEO = {
  theme: 'jlab',
  scenes: [
    { dur: 2.6, kicker: 'JLAB', title: 'تبي إعلان يوقف التمرير؟', hl: [1, 3],
      card: { type: 'big', text: 'JLab', sub: 'من صورك بس' } },

    { dur: 3.4, kicker: 'KINDERGARTEN', title: 'روضتك؟ إعلان يفرّح الأهالي', hl: [3],
      card: { type: 'chat', name: 'JLab', messages: [
        { me: true, text: 'عندنا حفل تخرج 🎓' },
        { me: false, text: 'أرسلي الصور ونسوي لك فيديو' },
      ] } },

    { dur: 3.6, kicker: 'SERVICES', title: 'ومو بس الروضات…', hl: [1],
      card: { type: 'tiles', items: [
        { icon: '👩‍🏫', name: 'معلمات' }, { icon: '🏪', name: 'محلات' },
        { icon: '🎒', name: 'طلاب' }, { icon: '🏠', name: 'مشاريع منزلية' },
      ] } },

    { dur: 2.8, kicker: 'NO SHOOTING', title: 'لازم تصوّر؟', hl: [1],
      card: { type: 'strike', at: 1.1, lines: ['كاميرا + إضاءة', 'تصوير ساعات', 'مونتاج طويل'] },
      sticker: { text: 'لا ✓', at: 1.6 } },

    { dur: 3.2, step: '01/02', kicker: 'HOW', title: 'ترسل صورك ونحن نسوي الباقي', hl: [1],
      card: { type: 'prompt', text: 'هذي صور محلي', result: 'إعلانك جاهز', resultSub: 'موشن · تصميم · AI', chips: ['ريلز', 'ستوري', 'بوست'] } },

    { dur: 3.2, kicker: 'FOLLOW', title: 'تابع JLab', hl: [1],
      card: { type: 'profile', avatar: 'J', name: 'JLab', handle: '@jlab.bh', buttons: ['تابع', 'أرسل', 'احفظ'], clickOrder: [0], clickAt: 1.3 } },
  ],
};
