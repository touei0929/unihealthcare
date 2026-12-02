/* ============================================================
   유니헬스케어 — 공통 스크립트
   ============================================================ */
(function () {
  'use strict';

  /* ---- 1. 스크롤 시 헤더 배경 ---- */
  var header = document.getElementById('header');
  var onScroll = function () {
    if (!header) return;
    header.classList.toggle('is-solid', window.scrollY > 20);
  };
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  /* ---- 2. 모바일 메뉴 ---- */
  var toggle = document.getElementById('navtoggle');
  var gnb = document.getElementById('gnb');

  var closeNav = function () {
    document.body.classList.remove('nav-open');
    if (toggle) toggle.setAttribute('aria-expanded', 'false');
  };

  if (toggle && gnb) {
    toggle.addEventListener('click', function () {
      var open = document.body.classList.toggle('nav-open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      toggle.setAttribute('aria-label', open ? '메뉴 닫기' : '메뉴 열기');
    });

    // 메뉴 안의 링크를 누르면 닫기
    gnb.addEventListener('click', function (e) {
      if (e.target.closest('a')) closeNav();
    });

    // ESC 로 닫기
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') closeNav();
    });

    // 데스크톱 폭으로 돌아오면 닫기
    window.addEventListener('resize', function () {
      if (window.innerWidth > 860) closeNav();
    });
  }

  /* ---- 3. 진료과별 장비 탭 ---- */
  var tablist = document.querySelector('.depts__tabs');

  if (tablist) {
    var tabs = Array.prototype.slice.call(tablist.querySelectorAll('.depts__tab'));

    var selectTab = function (tab, focus) {
      tabs.forEach(function (t) {
        var on = (t === tab);
        t.setAttribute('aria-selected', on ? 'true' : 'false');

        var panel = document.getElementById(t.getAttribute('aria-controls'));
        if (!panel) return;
        // hidden 속성과 클래스를 함께 관리해야 display 규칙이 충돌하지 않습니다
        if (on) {
          panel.removeAttribute('hidden');
          panel.classList.add('is-on');
        } else {
          panel.classList.remove('is-on');
          panel.setAttribute('hidden', '');
        }
      });
      if (focus) tab.focus();
    };

    tablist.addEventListener('click', function (e) {
      var tab = e.target.closest('.depts__tab');
      if (tab) selectTab(tab, false);
    });

    // ← → 키로 탭 이동
    tablist.addEventListener('keydown', function (e) {
      var i = tabs.indexOf(document.activeElement);
      if (i < 0) return;

      var next = null;
      if (e.key === 'ArrowRight') next = tabs[(i + 1) % tabs.length];
      else if (e.key === 'ArrowLeft') next = tabs[(i - 1 + tabs.length) % tabs.length];
      else if (e.key === 'Home') next = tabs[0];
      else if (e.key === 'End') next = tabs[tabs.length - 1];

      if (next) {
        e.preventDefault();
        selectTab(next, true);
      }
    });
  }

  /* ---- 4. 스크롤 연동 스테이지 (about.html) ----
     긴 구간(.stage__track)을 지나는 동안 화면에 붙어 있는 .stage__pin 안에서
     장비 사진(.shot)이 오른쪽에서 하나씩 들어옵니다.
     스크롤을 되감으면 그대로 되돌아갑니다.

     좁은 화면에서는 고정을 쓰지 않고, 화면에 들어올 때 한 번만 등장시킵니다. */
  var stages = document.querySelectorAll('[data-stage]');

  if (stages.length) {
    var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
    var wide = window.matchMedia('(min-width: 861px)');

    var showAll = function () {
      Array.prototype.forEach.call(document.querySelectorAll('.shot'), function (el) {
        el.style.opacity = '1';
        el.style.transform = 'none';
      });
      Array.prototype.forEach.call(document.querySelectorAll('.stage__bar i'), function (el) {
        el.style.width = '100%';
      });
    };

    var clamp = function (v) { return v < 0 ? 0 : v > 1 ? 1 : v; };

    var paint = function () {
      Array.prototype.forEach.call(stages, function (stage) {
        var track = stage.querySelector('.stage__track');
        var pin = stage.querySelector('.stage__pin');
        var shots = stage.querySelectorAll('.shot');
        var bar = stage.querySelector('.stage__bar i');
        if (!track || !pin || !shots.length) return;

        // 고정 구간을 얼마나 지나왔는지 (0 ~ 1)
        // 화면에 붙기 시작하는 지점은 track 의 위쪽이 아니라
        // sticky 의 top 값(헤더 높이)만큼 내려온 위치입니다.
        var stickyTop = parseFloat(getComputedStyle(pin).top) || 0;
        var span = track.offsetHeight - pin.offsetHeight;
        var passed = stickyTop - track.getBoundingClientRect().top;
        var p = span > 0 ? clamp(passed / span) : 1;

        if (bar) bar.style.width = (p * 100).toFixed(1) + '%';

        // 사진마다 등장 구간을 조금씩 겹쳐 둡니다.
        // 장수가 늘어도 마지막 장이 구간 안에서 끝나도록 간격을 나눠 씁니다.
        var step = 0.68 / Math.max(1, shots.length - 1);
        Array.prototype.forEach.call(shots, function (shot, i) {
          var from = 0.04 + i * step;
          var sp = clamp((p - from) / 0.28);
          shot.style.opacity = sp.toFixed(3);
          shot.style.transform = 'translateX(' + ((1 - sp) * 110).toFixed(1) + 'px)';
        });
      });
    };

    var ticking = false;
    var onScroll = function () {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(function () { paint(); ticking = false; });
    };

    // 좁은 화면: 고정 없이 한 번만 등장
    var observeOnce = function () {
      if (!('IntersectionObserver' in window)) return showAll();
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          if (!e.isIntersecting) return;
          e.target.classList.add('is-in');
          io.unobserve(e.target);
        });
      }, { threshold: 0.2 });
      Array.prototype.forEach.call(document.querySelectorAll('.shot'), function (el, i) {
        el.style.transitionDelay = (i % 4) * 90 + 'ms';
        io.observe(el);
      });
    };

    var mode = null;
    var setup = function () {
      var next = reduce.matches ? 'off' : wide.matches ? 'scroll' : 'once';
      if (next === mode) return;
      mode = next;

      window.removeEventListener('scroll', onScroll);
      Array.prototype.forEach.call(document.querySelectorAll('.shot'), function (el) {
        el.style.cssText = '';
        el.classList.remove('is-in');
      });

      if (mode === 'off') return showAll();
      if (mode === 'scroll') {
        window.addEventListener('scroll', onScroll, { passive: true });
        paint();
      } else {
        observeOnce();
      }
    };

    setup();
    window.addEventListener('resize', setup);
    window.addEventListener('load', function () { if (mode === 'scroll') paint(); });
  }

  /* ---- 5. 스크롤 등장 효과 — 제거됨 ----
     섹션마다 떠오르는 연출을 걷어내고 첫 화면 진입 한 번만 남겼습니다.
     해당 애니메이션은 style.css 의 @keyframes heroIn 이 담당하며
     자바스크립트가 필요 없습니다. HTML 의 .reveal 클래스는 무해합니다. */
})();
