# design

import pygame, math, sys
from utils.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    LAND_WIDTH, RIVER_X1, RIVER_X2, RIVER_WIDTH, LAND_Y, LAND_HEIGHT, BOAT_Y,
    C_SKY_TOP, C_SKY_BOT, C_WATER_TOP, C_WATER_BOT, C_LAND, C_GRASS_EDGE,
    C_WHITE, C_BLACK, C_GOLD, C_RED, C_BLOOD_RED, C_DARK_PANEL, C_PANEL_BORDER,
    C_PARTICLE_WIN, C_PARTICLE_LOSE, C_PARTICLE_FOG,
    C_PANEL_BG, C_PANEL_BORDER2, C_TITLE_RED, C_TITLE_GREEN, C_SUBTITLE,
    C_BODY_WHITE, C_SCORE_GOLD, C_BTN_BG, C_BTN_HOVER_BG, C_BTN_BORDER,
    C_BTN_HOVER_BDR, C_HUD_BG, C_HINT_BTN, C_HINT_BTN_HOV,
    C_HINT_PANEL_BG, C_HINT_TITLE, C_WARNING,
    COUNTDOWN_STEPS, COUNTDOWN_DURATION, LEVEL_CONFIG, TEXT,
)
from utils.particles     import ParticleSystem
from classes.level       import Level
from classes.score_manager import ScoreManager


# Helpers 

def _grad(surf, rect, top, bot):
    x, y, w, h = rect
    for i in range(h):
        r = top[0]+(bot[0]-top[0])*i//h
        g = top[1]+(bot[1]-top[1])*i//h
        b = top[2]+(bot[2]-top[2])*i//h
        pygame.draw.line(surf,(r,g,b),(x,y+i),(x+w,y+i))

def _panel(surf, rect, bg=C_PANEL_BG, border=C_PANEL_BORDER2, alpha=230, radius=14):
    s = pygame.Surface((rect[2],rect[3]), pygame.SRCALPHA)
    s.fill((*bg, alpha))
    surf.blit(s,(rect[0],rect[1]))
    pygame.draw.rect(surf, border, rect, 3, border_radius=radius)

def _tc(surf, text, font, color, cx, cy):
    img = font.render(text, True, color)
    surf.blit(img,(cx-img.get_width()//2, cy-img.get_height()//2))
    return img.get_height()

def _wrap(text, font, max_w):
    words, lines, line = text.split(), [], ""
    for w in words:
        t = line+(" " if line else "")+w
        if font.size(t)[0] < max_w: line = t
        else:
            if line: lines.append(line)
            line = w
    if line: lines.append(line)
    return lines

def _btn(surf, rect, label, font, hover=False, border_col=None):
    bg  = C_BTN_HOVER_BG if hover else C_BTN_BG
    brd = (border_col or (C_BTN_HOVER_BDR if hover else C_BTN_BORDER))
    pygame.draw.rect(surf, bg,  rect, border_radius=22)
    pygame.draw.rect(surf, brd, rect, 2, border_radius=22)
    _tc(surf, label, font, C_WHITE, rect.centerx, rect.centery)


class GameManager:
    TOTAL_LEVELS = 3

    def __init__(self, screen, font_big, font_title, font_body, font_small):
        self.screen     = screen
        self.F_BIG      = font_big      # Impact 54 — titles
        self.F_TITLE    = font_title    # Impact 32 — level names
        self.F_BODY     = font_body     # Segoe 24  — body
        self.F_SMALL    = font_small    # Segoe 17  — labels

        self.state      = "menu"
        self.lang       = "en"
        self.cur_lvl    = 1
        self.level      = None
        self.score_mgr  = ScoreManager()
        self.particles  = ParticleSystem()

        self._tick      = 0.0
        self._fog_t     = 0.0
        self._ov_t      = 0.0          # overlay timer
        self._ls        = None         # last LevelScore

        # hint — max 2 uses per full game
        self.hints_left = 2

        # countdown
        self._cd_step   = 0
        self._cd_frame  = 0
        self._cd_zoom   = 3.0
        self._cd_flash  = 0

        # menu
        cx = SCREEN_WIDTH//2
        self._mbtn = [pygame.Rect(cx-150,y,300,52) for y in [300,368,436,504]]
        self._mhov = [False]*4

    #T()
    def T(self, key):
        return TEXT.get(key,{}).get(self.lang, key)

    def toggle_lang(self):
        self.lang = "bm" if self.lang=="en" else "en"

    #Transitions
    def goto_menu(self):
        self.state="menu"; self.level=None; self.particles.clear()

    def start_game(self):
        self.cur_lvl=1; self.score_mgr.reset()
        self.hints_left=2
        self._start_level(1)

    def _start_level(self, n):
        self.cur_lvl=n; self.level=Level(n)
        self.particles.clear(); self.state="level_intro"; self._ov_t=0.0

    def _begin_countdown(self):
        self.state="countdown"
        self._cd_step=0; self._cd_frame=0; self._cd_zoom=3.0; self._cd_flash=0

    def _next_level(self):
        nxt = self.cur_lvl+1
        if nxt > self.TOTAL_LEVELS:
            self.state="final_score"; self._ov_t=0.0
            self.particles.spawn_explosion(SCREEN_WIDTH//2,SCREEN_HEIGHT//2,C_PARTICLE_WIN,120)
        else:
            self._start_level(nxt)

    def _win(self):
        self._ls = self.score_mgr.record_level(
            self.cur_lvl, self.level.moves,
            self.level.time_elapsed, self.level.time_limit)
        self.state="win_level"; self._ov_t=0.0
        self.particles.spawn_explosion(SCREEN_WIDTH//2,SCREEN_HEIGHT//2,C_PARTICLE_WIN,80)
        self.particles.spawn_sparkle(SCREEN_WIDTH//2,SCREEN_HEIGHT//2-60,count=50)

    def _lose(self):
        self.state="lose"; self._ov_t=0.0
        self.particles.spawn_explosion(SCREEN_WIDTH//2,SCREEN_HEIGHT//2,C_PARTICLE_LOSE,60)
        self.particles.spawn_lose_drip(SCREEN_WIDTH//2,100,count=50)

    #Update
    def update(self, dt):
        self._tick += dt/1000.0
        self.particles.update()

        self._fog_t += dt/1000.0
        if self._fog_t>0.9 and self.state in ("playing","paused","win_level","lose"):
            self._fog_t=0.0
            self.particles.spawn_fog(RIVER_X1+RIVER_WIDTH//2,BOAT_Y-20,
                                     C_PARTICLE_FOG,4,RIVER_WIDTH-60)

        if self.state=="level_intro":   self._ov_t += dt/1000.0
        elif self.state=="countdown":   self._update_cd(dt)
        elif self.state=="playing":
            ev = self.level.update(dt, self.particles)
            if ev=="win":  self._win()
            elif ev=="lose": self._lose()
        elif self.state in ("win_level","lose","final_score"):
            self._ov_t += dt/1000.0

    def _update_cd(self, dt):
        self._cd_frame += 1
        prog = self._cd_frame/COUNTDOWN_DURATION
        self._cd_zoom = max(1.0, 3.0-2.0*prog)
        if self._cd_frame==1:
            _,col = COUNTDOWN_STEPS[self._cd_step]
            self.particles.spawn_countdown_flash(col,70)
            self._cd_flash=255
        self._cd_flash = max(0,self._cd_flash-10)
        if self._cd_frame>=COUNTDOWN_DURATION:
            self._cd_step+=1; self._cd_frame=0; self._cd_zoom=3.0
            if self._cd_step>=len(COUNTDOWN_STEPS):
                self.state="playing"; self.level.state="playing"

    #Events
    def handle_event(self, ev):
        mx,my = pygame.mouse.get_pos()
        if ev.type==pygame.KEYDOWN:      self._key(ev.key)
        elif ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1: self._click(mx,my)
        elif ev.type==pygame.MOUSEMOTION: self._hover(mx,my)

    def _key(self, k):
        if k==pygame.K_l: self.toggle_lang(); return
        if self.state=="menu" and k==pygame.K_ESCAPE: pygame.quit(); sys.exit()
        elif self.state=="playing":
            if k==pygame.K_SPACE: self.level.sail()
            elif k==pygame.K_h:
                if not self.level.show_hint and self.hints_left > 0:
                    self.level.toggle_hint()
                    self.hints_left -= 1
                elif self.level.show_hint:
                    self.level.toggle_hint()
            elif k==pygame.K_p:   self.level.pause(); self.state="paused"
            elif k==pygame.K_r:   self._start_level(self.cur_lvl)
            elif k==pygame.K_m:   self.goto_menu()
        elif self.state=="paused":
            if k==pygame.K_p:     self.level.resume(); self.state="playing"
            elif k==pygame.K_r:   self._start_level(self.cur_lvl)
            elif k==pygame.K_m:   self.goto_menu()
        elif self.state=="lose":
            if k==pygame.K_r:     self._start_level(self.cur_lvl)
            elif k==pygame.K_m:   self.goto_menu()
        elif self.state=="win_level":
            if k in (pygame.K_RETURN,pygame.K_SPACE): self._next_level()
        elif self.state=="instructions":
            if k in (pygame.K_ESCAPE,pygame.K_m): self.state="menu"
        elif self.state=="final_score":
            if k==pygame.K_m: self.goto_menu()

    def _click(self, mx, my):
        if self.state=="menu":
            for i,r in enumerate(self._mbtn):
                if r.collidepoint(mx,my):
                    if i==0: self.start_game()
                    elif i==1: self.state="instructions"
                    elif i==2: self.toggle_lang()
                    elif i==3: pygame.quit(); sys.exit()

        elif self.state=="level_intro":
            if self._ov_t>1.0: self._begin_countdown()

        elif self.state=="playing":
            self._game_click(mx,my)

        elif self.state=="lose":
            cx=SCREEN_WIDTH//2; cy=SCREEN_HEIGHT//2
            r1=pygame.Rect(cx-160,cy+80,140,46)
            r2=pygame.Rect(cx+20, cy+80,140,46)
            if r1.collidepoint(mx,my): self._start_level(self.cur_lvl)
            elif r2.collidepoint(mx,my): self.goto_menu()

        elif self.state=="win_level":
            cy=SCREEN_HEIGHT//2
            nr=pygame.Rect(SCREEN_WIDTH//2-120,cy+160,240,50)
            if nr.collidepoint(mx,my): self._next_level()

        elif self.state=="final_score":
            cx=SCREEN_WIDTH//2
            if pygame.Rect(cx-110,490,220,46).collidepoint(mx,my): self.goto_menu()

        elif self.state=="instructions":
            br=pygame.Rect(SCREEN_WIDTH//2-90,SCREEN_HEIGHT-58,180,40)
            if br.collidepoint(mx,my): self.state="menu"

    def _game_click(self, mx, my):
        if not self.level or self.level.state!="playing": return
        # hint btn
        hr=pygame.Rect(SCREEN_WIDTH-145,48,136,34)
        if hr.collidepoint(mx,my):
            if not self.level.show_hint and self.hints_left > 0:
                self.level.toggle_hint()
                self.hints_left -= 1
            elif self.level.show_hint:
                self.level.toggle_hint()
            return
        # sail btn
        sr=pygame.Rect(SCREEN_WIDTH//2-70,SCREEN_HEIGHT-58,140,44)
        if sr.collidepoint(mx,my): self.level.sail(); return
        # entity click
        for name,e in self.level.entities.items():
            if math.hypot(mx-e.draw_x,my-e.draw_y)<e.size+8:
                if e.side=="boat" and not e.is_ferryman: self.level.try_unboard(name)
                elif not e.is_ferryman: self.level.try_select(name)
                return

    def _hover(self, mx, my):
        if self.state=="menu":
            for i,r in enumerate(self._mbtn): self._mhov[i]=r.collidepoint(mx,my)
        if self.level and self.state=="playing":
            for e in self.level.entities.values(): e.set_hover(mx,my)

    #Master draw
    def draw(self):
        self._bg()
        if   self.state=="menu":          self._draw_menu()
        elif self.state=="instructions":  self._draw_inst()
        elif self.state=="level_intro":   self._draw_intro()
        elif self.state=="countdown":     self._draw_scene(); self._draw_cd()
        elif self.state in ("playing","paused"):
            self._draw_scene(); self._draw_hud()
            if self.state=="paused": self._draw_pause()
        elif self.state=="win_level":
            self._draw_scene(); self._draw_hud(); self._draw_win()
        elif self.state=="lose":
            self._draw_scene(); self._draw_hud(); self._draw_lose()
        elif self.state=="final_score":   self._draw_final()
        self.particles.draw(self.screen)

    #Background
    def _bg(self):
        surf=self.screen; t=self._tick
        _grad(surf,(0,0,SCREEN_WIDTH,LAND_Y),C_SKY_TOP,C_SKY_BOT)
        # stars
        for i,(sx,sy) in enumerate([(50,25),(130,55),(280,18),(410,48),(560,22),
                                     (700,40),(800,18),(870,55),(200,38),(650,12)]):
            a=int(160+90*math.sin(t*1.2+i*0.7)); r=1 if i%3==0 else 2
            s=pygame.Surface((r*2+2,r*2+2),pygame.SRCALPHA)
            pygame.draw.circle(s,(255,255,255,a),(r+1,r+1),r)
            surf.blit(s,(sx-r,sy-r))
        # blood moon
        mx2,my2=820,65
        for gr in range(35,18,-4):
            ga=max(0,40-(35-gr)*6); ms=pygame.Surface((gr*2,gr*2),pygame.SRCALPHA)
            pygame.draw.circle(ms,(200,30,30,ga),(gr,gr),gr); surf.blit(ms,(mx2-gr,my2-gr))
        pygame.draw.circle(surf,(220,50,50),(mx2,my2),28)
        pygame.draw.circle(surf,(180,20,20),(mx2,my2),28,2)
        # river
        _grad(surf,(RIVER_X1,LAND_Y,RIVER_WIDTH,LAND_HEIGHT),C_WATER_TOP,C_WATER_BOT)
        for row in range(4):
            wy=LAND_Y+40+row*70
            for wx in range(RIVER_X1,RIVER_X2,45):
                off=math.sin(t*1.5+wx*0.04+row*0.8)*5
                pygame.draw.arc(surf,(20,60,120),(wx,wy+off,38,10),0,math.pi,2)
        # shores
        pygame.draw.rect(surf,C_LAND,(0,LAND_Y,LAND_WIDTH,LAND_HEIGHT))
        pygame.draw.rect(surf,C_LAND,(RIVER_X2,LAND_Y,LAND_WIDTH,LAND_HEIGHT))
        for i in range(0,LAND_WIDTH,22):
            h2=8+(i*13+5)%10
            pygame.draw.rect(surf,C_GRASS_EDGE,(i,LAND_Y,14,h2),border_radius=3)
        for i in range(RIVER_X2,SCREEN_WIDTH,22):
            h2=8+(i*13+5)%10
            pygame.draw.rect(surf,C_GRASS_EDGE,(i,LAND_Y,14,h2),border_radius=3)
        # labels
        sl=self.F_SMALL.render("◄ START",True,(120,200,120))
        gl=self.F_SMALL.render("GOAL ►",True,C_SCORE_GOLD)
        surf.blit(sl,(LAND_WIDTH//2-sl.get_width()//2,LAND_Y+8))
        surf.blit(gl,(RIVER_X2+LAND_WIDTH//2-gl.get_width()//2,LAND_Y+8))
        # trees
        for tx in [55,148,RIVER_X2+50,RIVER_X2+142]: self._tree(surf,tx,LAND_Y)

    def _tree(self,surf,x,by):
        pygame.draw.line(surf,(15,40,10),(x,by),(x,by-70),5)
        for bx2,by2,ex,ey in [(x,by-45,x-28,by-65),(x,by-45,x+24,by-62),
                                (x,by-60,x-18,by-75),(x,by-55,x+14,by-72)]:
            pygame.draw.line(surf,(15,40,10),(bx2,by2),(ex,ey),3)
        # pine triangle
        pygame.draw.polygon(surf,(20,80,20),[(x,by-110),(x-22,by-60),(x+22,by-60)])
        pygame.draw.polygon(surf,(25,100,25),[(x,by-90),(x-18,by-55),(x+18,by-55)])

    #Menu
    def _draw_menu(self):
        surf=self.screen; cx=SCREEN_WIDTH//2; t=self._tick
        ov=pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT),pygame.SRCALPHA)
        ov.fill((0,0,0,100)); surf.blit(ov,(0,0))

        # title
        t1=self.F_BIG.render(self.T("menu_title"),True,C_TITLE_RED)
        t2=self.F_BODY.render(self.T("menu_subtitle"),True,C_SUBTITLE)
        surf.blit(t1,(cx-t1.get_width()//2,100))
        surf.blit(t2,(cx-t2.get_width()//2,168))
        pygame.draw.line(surf,C_PANEL_BORDER2,(cx-220,200),(cx+220,200),2)

        # buttons
        labels=[self.T("menu_start"),self.T("menu_instructions"),
                self.T("menu_language"),self.T("menu_exit")]
        for i,(r,lbl) in enumerate(zip(self._mbtn,labels)):
            _btn(surf,r,lbl,self.F_BODY,self._mhov[i])

        # footer
        ft=self.F_SMALL.render(
            "L = togol bahasa  |  ESC = keluar" if self.lang=="bm"
            else "L = toggle language  |  ESC = exit",True,(100,80,140))
        surf.blit(ft,(cx-ft.get_width()//2,SCREEN_HEIGHT-26))

    #Instructions
    def _draw_inst(self):
        surf=self.screen; cx=SCREEN_WIDTH//2
        ov=pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT),pygame.SRCALPHA)
        ov.fill((0,0,0,160)); surf.blit(ov,(0,0))
        _panel(surf,(cx-330,30,660,SCREEN_HEIGHT-80))

        _tc(surf,self.T("inst_title"),self.F_TITLE,C_SCORE_GOLD,cx,66)
        pygame.draw.line(surf,C_SCORE_GOLD,(cx-280,90),(cx+280,90),1)

        lines=TEXT["inst_lines_bm"] if self.lang=="bm" else TEXT["inst_lines_en"]
        for i,ln in enumerate(lines):
            col=(C_WARNING if ln.startswith("WARNING") or ln.startswith("AMARAN")
                 else C_SCORE_GOLD if ln.startswith("Controls") or ln.startswith("Kawalan")
                 else C_BODY_WHITE)
            lbl=self.F_SMALL.render(ln,True,col)
            surf.blit(lbl,(cx-280,100+i*24))

        mx2,my2=pygame.mouse.get_pos()
        br=pygame.Rect(cx-90,SCREEN_HEIGHT-56,180,38)
        _btn(surf,br,"← Back / Kembali",self.F_SMALL,br.collidepoint(mx2,my2))

    #Level intro 
    def _draw_intro(self):
        surf=self.screen; cx=SCREEN_WIDTH//2; cy=SCREEN_HEIGHT//2; t=self._ov_t
        alpha=min(200,int(t*180))
        ov=pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT),pygame.SRCALPHA)
        ov.fill((0,0,0,alpha)); surf.blit(ov,(0,0))
        if t<0.3: return

        _panel(surf,(cx-330,cy-170,660,340))

        name=self.level.cfg["name_bm" if self.lang=="bm" else "name_en"]
        story=self.level.cfg["story_bm" if self.lang=="bm" else "story_en"]

        n_lbl=self.F_TITLE.render(name,True,C_TITLE_RED)
        surf.blit(n_lbl,(cx-n_lbl.get_width()//2,cy-152))

        # word wrap story
        lines=_wrap(story,self.F_SMALL,580)
        for i,ln in enumerate(lines[:7]):
            lbl=self.F_SMALL.render(ln,True,C_BODY_WHITE)
            surf.blit(lbl,(cx-lbl.get_width()//2,cy-108+i*22))

        # ferryman + timer
        fw_key="ferryman_label"
        fw_name=self.level.cfg.get("ferryman_label",{}).get(self.lang, self.level.cfg["ferryman"])
        fw_lbl=self.T(fw_key)
        info=f"{fw_lbl}: {fw_name}  |  Timer: {self.level.cfg['timer']}s"
        il=self.F_SMALL.render(info,True,C_SCORE_GOLD)
        surf.blit(il,(cx-il.get_width()//2,cy+68))

        if t>1.0 and int(t*3)%2==0:
            cl=self.F_SMALL.render(
                "klik untuk bermula..." if self.lang=="bm" else "Click to begin...",
                True,C_SUBTITLE)
            surf.blit(cl,(cx-cl.get_width()//2,cy+100))

    #Countdown 
    def _draw_cd(self):
        surf=self.screen; cx,cy=SCREEN_WIDTH//2,SCREEN_HEIGHT//2
        if self._cd_step>=len(COUNTDOWN_STEPS): return
        label,color=COUNTDOWN_STEPS[self._cd_step]
        if self._cd_flash>0:
            fl=pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT),pygame.SRCALPHA)
            fl.fill((*color,self._cd_flash)); surf.blit(fl,(0,0))
        # cap font size — max 120px, zoom from 1.5x to 1.0x only
        zoom  = max(1.0, 1.5 - 0.5 * (self._cd_frame / COUNTDOWN_DURATION))
        fsize = min(120, max(40, int(72 * zoom)))
        try: f=pygame.font.SysFont("arial",fsize,bold=True)
        except: f=self.F_BIG
        txt=f.render(label,True,color)
        for gr in [20,12,6]:
            gs=pygame.Surface((txt.get_width()+gr*2,txt.get_height()+gr*2),pygame.SRCALPHA)
            pygame.draw.rect(gs,(*color,max(0,50-gr*3)),(0,0,gs.get_width(),gs.get_height()),border_radius=10)
            surf.blit(gs,(cx-txt.get_width()//2-gr,cy-txt.get_height()//2-gr))
        surf.blit(txt,(cx-txt.get_width()//2,cy-txt.get_height()//2))

    #Game scene 
    def _draw_scene(self):
        if self.level:
            self.level.draw(self.screen,self.F_SMALL,self.F_BODY,self.lang)

    #HUD
    def _draw_hud(self):
        surf=self.screen; cx=SCREEN_WIDTH//2; t=self._tick
        # top bar
        pygame.draw.rect(surf,C_HUD_BG,(0,0,SCREEN_WIDTH,44))
        pygame.draw.line(surf,C_PANEL_BORDER2,(0,44),(SCREEN_WIDTH,44),2)

        # level name
        name=self.level.cfg["name_bm" if self.lang=="bm" else "name_en"]
        nl=self.F_SMALL.render(name,True,C_BODY_WHITE)
        surf.blit(nl,(10,13))

        # moves
        mv=f"{self.T('hud_moves')}: {self.level.moves}"
        ml=self.F_SMALL.render(mv,True,C_BODY_WHITE)
        surf.blit(ml,(cx-ml.get_width()//2,13))

        # timer
        pct=self.level.timer/self.level.time_limit
        tcol=(C_RED if pct<0.25 else C_SCORE_GOLD if pct<0.5 else (180,220,180))
        if pct<0.25:
            pulse=int(200+55*math.sin(t*8)); tcol=(255,pulse,pulse)
        tm=f"{self.T('hud_time')}: {int(self.level.timer)}s"
        tl=self.F_SMALL.render(tm,True,tcol)
        surf.blit(tl,(SCREEN_WIDTH-tl.get_width()-10,13))

        # hint button — green pill with counter
        mx2,my2=pygame.mouse.get_pos()
        hr=pygame.Rect(SCREEN_WIDTH-145,50,136,34)
        hint_disabled = (self.hints_left <= 0 and not self.level.show_hint)
        hbg = (40,40,40) if hint_disabled else (C_HINT_BTN_HOV if hr.collidepoint(mx2,my2) or self.level.show_hint else C_HINT_BTN)
        hbrd = (80,80,80) if hint_disabled else (100,220,120)
        pygame.draw.rect(surf,hbg,hr,border_radius=17)
        pygame.draw.rect(surf,hbrd,hr,2,border_radius=17)
        hint_lbl=self.T("hud_hint")
        hint_txt=f"{hint_lbl} ({self.hints_left})"
        hl=self.F_SMALL.render(hint_txt,True,(120,120,120) if hint_disabled else C_WHITE)
        surf.blit(hl,(hr.centerx-hl.get_width()//2,hr.centery-hl.get_height()//2))

        # sail button — green pill bottom centre
        sr=pygame.Rect(cx-70,SCREEN_HEIGHT-58,140,44)
        moving=self.level.boat.moving
        sbg=(30,100,50) if moving else (40,160,70)
        sbrd=(60,180,80) if moving else (80,220,100)
        pygame.draw.rect(surf,sbg,sr,border_radius=22)
        pygame.draw.rect(surf,sbrd,sr,2,border_radius=22)
        stxt=self.T("hud_sailing") if moving else self.T("hud_sail")
        sl=self.F_BODY.render(stxt,True,C_WHITE)
        surf.blit(sl,(sr.centerx-sl.get_width()//2,sr.centery-sl.get_height()//2))

        # timer bar
        bw,bh=400,10; bx=(SCREEN_WIDTH-bw)//2; by=SCREEN_HEIGHT-18
        pygame.draw.rect(surf,(40,20,60),(bx,by,bw,bh),border_radius=5)
        fw2=int(bw*pct)
        if fw2>0:
            pygame.draw.rect(surf,tcol,(bx,by,fw2,bh),border_radius=5)
        pygame.draw.rect(surf,C_PANEL_BORDER2,(bx,by,bw,bh),2,border_radius=5)

        # controls hint
        hints=("P:Jeda  R:Semula  M:Menu  H:Petunjuk  L:Bahasa"
               if self.lang=="bm" else "P:Pause  R:Restart  M:Menu  H:Hint  L:Lang")
        ht=self.F_SMALL.render(hints,True,(80,60,110))
        surf.blit(ht,(6,SCREEN_HEIGHT-22))

    #Pause
    def _draw_pause(self):
        surf=self.screen; cx,cy=SCREEN_WIDTH//2,SCREEN_HEIGHT//2
        ov=pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT),pygame.SRCALPHA)
        ov.fill((0,0,0,150)); surf.blit(ov,(0,0))
        _panel(surf,(cx-220,cy-120,440,240))
        _tc(surf,self.T("hud_pause"),self.F_BIG,C_SCORE_GOLD,cx,cy-60)
        for i,k in enumerate(["hud_resume","hud_restart","hud_menu"]):
            _tc(surf,self.T(k),self.F_SMALL,C_BODY_WHITE,cx,cy+10+i*32)

    #Win level
    def _draw_win(self):
        surf=self.screen; cx,cy=SCREEN_WIDTH//2,SCREEN_HEIGHT//2; t=self._ov_t
        alpha=min(210,int(t*200))
        ov=pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT),pygame.SRCALPHA)
        ov.fill((0,0,0,alpha)); surf.blit(ov,(0,0))
        if t<0.2: return

        _panel(surf,(cx-300,cy-180,600,390))
        _tc(surf,self.T("win_title"),self.F_BIG,C_TITLE_GREEN,cx,cy-148)

        # custom win message
        win_txt=self.level.win_msg.get(self.lang,"")
        lines=_wrap(win_txt,self.F_SMALL,540)
        for i,ln in enumerate(lines[:3]):
            lbl=self.F_SMALL.render(ln,True,C_BODY_WHITE)
            surf.blit(lbl,(cx-lbl.get_width()//2,cy-104+i*22))

        # score breakdown
        if self._ls:
            ls=self._ls
            pygame.draw.line(surf,C_SCORE_GOLD,(cx-240,cy-42),(cx+240,cy-42),1)
            rows=[
                (f"{self.T('hud_moves')}: {ls.moves}", C_BODY_WHITE),
                (f"{self.T('score_base')}: {ls.base_score}", C_BODY_WHITE),
                (f"{self.T('score_bonus')}: +{ls.time_bonus}", C_BODY_WHITE),
                (f"{self.T('score_total')} : {ls.total}", C_SCORE_GOLD),
            ]
            for i,(txt,col) in enumerate(rows):
                lbl=self.F_SMALL.render(txt,True,col)
                surf.blit(lbl,(cx-lbl.get_width()//2,cy-26+i*28))

        if t>0.6:
            is_last=self.cur_lvl>=self.TOTAL_LEVELS
            nr=pygame.Rect(cx-120,cy+160,240,50)
            mx2,my2=pygame.mouse.get_pos()
            # last level → "See Results" / "Lihat Keputusan", else "Next Level"
            if is_last:
                lbl_key = "see_results"
            else:
                lbl_key = "next_level"
            _btn(surf,nr,self.T(lbl_key),self.F_BODY,nr.collidepoint(mx2,my2))

    #Lose
    def _draw_lose(self):
        surf=self.screen; cx,cy=SCREEN_WIDTH//2,SCREEN_HEIGHT//2; t=self._ov_t
        alpha=min(210,int(t*180))
        ov=pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT),pygame.SRCALPHA)
        ov.fill((10,0,0,alpha)); surf.blit(ov,(0,0))
        if t<0.2: return

        _panel(surf,(cx-310,cy-160,620,320),border=C_TITLE_RED)
        _tc(surf,self.T("lose_title"),self.F_BIG,C_TITLE_RED,cx,cy-126)

        reason=self.level.lose_msg.get(self.lang,"")
        lines=_wrap(reason,self.F_SMALL,560)
        for i,ln in enumerate(lines[:4]):
            lbl=self.F_SMALL.render(ln,True,C_BODY_WHITE)
            surf.blit(lbl,(cx-lbl.get_width()//2,cy-70+i*24))

        mv=f"{self.T('hud_moves')}: {self.level.moves}"
        _tc(surf,mv,self.F_SMALL,(160,160,160),cx,cy+32)

        if t>0.5:
            mx2,my2=pygame.mouse.get_pos()
            r1=pygame.Rect(cx-160,cy+80,140,46)
            r2=pygame.Rect(cx+20, cy+80,140,46)
            for r,key in [(r1,"retry"),(r2,"main_menu")]:
                _btn(surf,r,self.T(key),self.F_BODY,r.collidepoint(mx2,my2),C_TITLE_RED)

    #Final score
    def _draw_final(self):
        surf=self.screen; cx=SCREEN_WIDTH//2
        ov=pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT),pygame.SRCALPHA)
        ov.fill((0,0,0,210)); surf.blit(ov,(0,0))
        _panel(surf,(cx-340,20,680,SCREEN_HEIGHT-36))

        _tc(surf,self.T("final_title"),self.F_BIG,C_TITLE_GREEN,cx,72)
        _tc(surf,self.T("final_sub"),self.F_BODY,C_SUBTITLE,cx,122)
        pygame.draw.line(surf,C_SCORE_GOLD,(cx-280,150),(cx+280,150),1)

        # dynamic y — grow with content
        y = 162
        for ln in self.score_mgr.final_summary(self.lang):
            col=(C_SCORE_GOLD if "TOTAL" in ln.upper() or "JUMLAH" in ln.upper()
                 else C_BODY_WHITE if ln.startswith("  L") or ln.startswith("  T")
                 else (180,180,180))
            lbl=self.F_SMALL.render(ln,True,col)
            surf.blit(lbl,(cx-260, y))
            y += 24

        y += 8
        pygame.draw.line(surf,C_PANEL_BORDER2,(cx-260,y),(cx+260,y),1)
        y += 12

        rank=self.score_mgr.rank()
        rc=self.score_mgr.rank_color()
        _tc(surf,f"RANK  {rank}",self.F_TITLE,rc,cx,y+20)
        _tc(surf,self.score_mgr.rank_label(self.lang),self.F_SMALL,rc,cx,y+46)

        btn_y = y + 72
        btn_y = min(btn_y, SCREEN_HEIGHT - 70)
        mx2,my2=pygame.mouse.get_pos()
        nr=pygame.Rect(cx-110, btn_y, 220,42)
        _btn(surf,nr,self.T("main_menu"),self.F_BODY,nr.collidepoint(mx2,my2))