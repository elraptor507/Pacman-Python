import pygame, sys
from random import choice
pygame.init()
def ruta(r):
    return sys._MEIPASS + "/" + r if hasattr(sys, "_MEIPASS") else r
info = pygame.display.Info()
Ancho = info.current_w
Alto = info.current_h - 75
ventana = pygame.display.set_mode((Ancho, Alto))
pygame.display.set_caption("Pacman")
icono = pygame.image.load(ruta("icono.png"))
pygame.display.set_icon(icono)
reloj = pygame.time.Clock()
pygame.mixer.init()
pygame.mixer.music.load(ruta("musica.mp3"))
victoria = pygame.mixer.Sound(ruta("victoria.mp3"))
derrota = pygame.mixer.Sound(ruta("derrota.mp3"))

def sn(e):
    return e.x == round(e.x) and e.y == round(e.y)

class O:
    def __init__(self,x,y,vx,vy):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy

class Entidad(O):
    def __init__(self, x, y, tipo, control, color):
        super().__init__(x, y, 0, 1)
        self.tipo = tipo
        self.control = control
        self.color = color

    def dibujar(self, j):
        if self.tipo == "pacman":
            v = [[-0.5, -0.5],
                 [-0.5, 0.5],
                 [0.5, 0.5],
                 [0.5, -0.5]]
            if self.vy == -1:
                v.insert(0, [0,0])
            elif self.vx == -1:
                v.insert(1, [0,0])
            elif self.vy == 1:
                v.insert(2, [0,0])
            else:
                v.insert(3, [0,0])

            pygame.draw.polygon(ventana, self.color, [[j.x(self.x + 0.5 + x), j.y(self.y + 0.5 + y)] for x,y in v])

        elif self.tipo == "fantasma":
            cuerpo = [[0,2,1,5],
                      [1,1,1,5],
                      [2,0,1,7],
                      [3,0,1,6],
                      [4,0,1,7],
                      [6,2,1,5],
                      [5,1,1,5]]
            ojos = [[1,2.5,2,2],
                    [4,2.5,2,2]]
            pupilas = [[1.5,3,1,1],
                       [4.5,3,1,1]]
            
            for l, color, dx, dy in [[cuerpo, self.color,0,0], [ojos,(255,255,255),0,0], [pupilas, (0,0,0), self.vx/2, self.vy/2]]:
                for x, y, sx, sy in l:
                    pygame.draw.rect(ventana, color, [j.x(self.x+(x+dx)/7), j.y(self.y+(y+dy)/7), sx*j.celda/7+1, sy*j.celda/7+1])


class Programa:
    def __init__(self, modo = "1P"):
        self.record = record
        self.porcentaje = 0
        self.modo = modo
        self.estado = "juego"
        self.fps = 144
        #CREAR MAPA
        self.celda = 50
        self.lx = Ancho//self.celda
        self.ly = Alto//self.celda
        self.mapa = [[1 for y in range(self.ly)] for x in range(self.lx)]
        self.nodos = []
        self.caminos = []
        self.puntos = []
        while len(self.nodos) < self.lx*self.ly//12:
            x = choice(range(self.lx)[1:-1])
            y = choice(range(self.ly)[1:-1])
            if x%2==1 and y%2==1 and [x,y] not in self.nodos:
                self.mapa[x][y] = 0
                self.nodos.append([x,y])
                self.caminos.append(O(x,y,0,1))
                self.caminos.append(O(x,y,0,-1))
                self.caminos.append(O(x,y,1,0))
                self.caminos.append(O(x,y,-1,0))

        #Caminos
        while self.caminos:
            c = choice(self.caminos)
            nx = c.x + c.vx
            ny = c.y + c.vy
            self.mapa[c.x][c.y] = 0

            if nx <= 0 or nx >= self.lx - 1 or ny <= 0 or ny >= self.ly -1:
                c.vx , c.vy = c.vy*choice([1, -1]), c.vx*choice([1, -1])
                continue

            n = self.mapa[c.x+1][c.y] + self.mapa[c.x-1][c.y] + self.mapa[c.x][c.y+1] + self.mapa[c.x][c.y-1]
            if n >= 3:
                c.x = nx
                c.y = ny
            else:
                self.caminos.remove(c)

        #PUNTOS
        for x in range(self.lx):
            for y in range(self.ly):
                if self.mapa[x][y] == 0:
                    self.puntos.append([x,y])

        self.puntos_len = len(self.puntos)

        #ENTIDADES
        self.entidades = []
        x,y = choice(self.nodos)
        if self.modo in ["1P", "2P"]:
            self.entidades.append(Entidad(x,y,"pacman", "player", (255,255,0)))
            if self.modo == "2P":
                E = Entidad(x,y,"pacman","player 2", (0,255,0))
                E.vy = -1
                self.entidades.append(E)
            for name, color in [["blinky",(255,0,0)],["pinky",(255,128,255)],["inky",(0,255,255)],["clyde",(255,128,0)]]:
                d = 0
                while d < min(self.lx/4, 10):
                    x2,y2 = choice(self.nodos)
                    d = ((x2-x)**2+(y2-y)**2)**0.5
                    if choice(range(1000)) == 0:
                        x,y = choice(self.nodos)
                self.entidades.append(Entidad(x2,y2,"fantasma",name, color))
        elif self.modo == "F":
            self.entidades.append(Entidad(x,y,"pacman","pacman",(255,255,0)))
            for name,color in [["player",(255,0,0)],["pinky",(255,128,255)],["inky",(0,255,255)],["clyde",(255,128,0)]]:
                d = 0
                while d < min(self.lx/4, 10):
                    x2,y2 = choice(self.nodos)
                    d = ((x2-x)**2 + (y2-y)**2)**0.5
                    if choice(range(1000)) == 0:
                        x,y = choice(self.nodos)
                self.entidades.append(Entidad(x2,y2,"fantasma",name,color))
        #MUSICA DE FONDO
        pygame.mixer.music.play(-1)

        #CREAR FONDO DEL MAPA
        self.fondo_mapa = pygame.Surface(ventana.get_size())
        self.fondo_mapa.fill((0, 0, 0))
        color_muro = (0, 0, 150)
        negro = (0, 0, 0)
        tercio = self.celda // 3 + 1

        for x in range(self.lx):
            for y in range(self.ly):
                if self.mapa[x][y] == 1:
                    px = self.x(x)
                    py = self.y(y)

                    pygame.draw.rect(self.fondo_mapa, color_muro, (px, py, self.celda, self.celda))

                    for i, j in ((0,0), (1,0), (-1,0), (0,1), (0,-1)):
                        if self.mapa[(x+i) % self.lx][(y+j) % self.ly] == 1:
                            rx = self.x(x + (1+i)/3)
                            ry = self.y(y + (1+j)/3)

                            pygame.draw.rect(self.fondo_mapa, negro, (rx, ry, tercio, tercio))

    def x(self,x):
        return x*self.celda + (Ancho%self.celda)//2
    
    def y(self,y):
        return y*self.celda + (Alto%self.celda)//2
    
    def mover(self, e, vel):
        dx = e.vx * vel / self.fps
        dy = e.vy * vel / self.fps

        t = 1.0
        cruza = False

        # cruce en X+
        if dx > 0:
            entero = int(e.x) + 1
            if e.x < entero <= e.x + dx:
                t = min(t, (entero - e.x) / dx)
                cruza = True

        # cruce en X-
        elif dx < 0:
            entero = int(e.x)
            if e.x + dx <= entero < e.x:
                t = min(t, (entero - e.x) / dx)
                cruza = True

        # cruce en Y+
        if dy > 0:
            entero = int(e.y) + 1
            if e.y < entero <= e.y + dy:
                t = min(t, (entero - e.y) / dy)
                cruza = True

        # cruce en Y-
        elif dy < 0:
            entero = int(e.y)
            if e.y + dy <= entero < e.y:
                t = min(t, (entero - e.y) / dy)
                cruza = True

        # si no cruza ningún entero en este frame
        if not cruza:
            e.x += dx
            e.y += dy
            return

        # primer intervalo
        e.x += dx * t
        e.y += dy * t

        e.x = round(e.x)
        e.y = round(e.y)

        self.pensar(e)

        # comer puntos justo después de pensar
        if e.tipo == "pacman":
            if [e.x, e.y] in self.puntos:
                self.puntos.remove([e.x, e.y])
                self.porcentaje = (self.puntos_len - len(self.puntos))*100/self.puntos_len
                if self.record < self.porcentaje:
                    self.record = self.porcentaje
                    global record
                    record = self.record

        # segundo intervalo
        restante = 1.0 - t

        if restante > 0:
            if self.mapa[round(e.x + 0.51 * e.vx)][round(e.y + 0.51 * e.vy)] == 0:
                e.x += e.vx * vel / self.fps * restante
                e.y += e.vy * vel / self.fps * restante
    
    def reglas(self):
        for e in self.entidades:
            # movimiento
            if self.mapa[round(e.x + 0.51*e.vx)][round(e.y + 0.51*e.vy)] == 0:
                if e.tipo == "pacman":
                    if self.modo in ["1P","2P"]:
                        self.mover(e, 6)
                    elif self.modo == "F":
                        self.mover(e, 7)

                elif e.tipo == "fantasma":
                    if self.modo == "1P":
                        self.mover(e, 4.8)

                    elif self.modo == "2P":
                        self.mover(e, 5.4)

                    elif self.modo == "F":
                        self.mover(e, 5)
            else:
                e.x = round(e.x)
                e.y = round(e.y)

            if e.tipo == "pacman":
                if [e.x, e.y] in self.puntos:
                    self.puntos.remove([e.x, e.y])

            #victoria
            if len(self.puntos) == 0:
                self.victoria()
                return

            #Derrota
            elif e.tipo == "fantasma":
                if any( round(p.x) == round(e.x) and round(p.y) == round(e.y) for p in self.entidades if p.tipo == "pacman"):
                    self.derrota()
                    return
                
    def victoria(self):
        if self.estado != "victoria":
            self.estado = "victoria"
            pygame.mixer.music.stop()
            victoria.play()
        duracion = 1 #segundos
        c = max((self.lx*self.ly - self.puntos_len)//(duracion*self.fps), 1)
        for e in self.entidades:
            e.vx = 0
            e.vy = 0
        for x in range(self.lx):
            for y in range(self.ly):
                if self.mapa[x][y] == 1:
                    self.mapa[x][y] = 0
                    c -= 1
                if c <= 0:
                    break
            if c <= 0:
                break
        else:
            self.__init__(self.modo)

    def derrota(self):
        if self.estado != "derrota":
            self.estado = "derrota"
            pygame.mixer.music.stop()
            derrota.play()
        duracion = 1 #segundos
        c = max(self.puntos_len // (duracion*self.fps), 1 )
        for e in self.entidades:
            e.vx = 0
            e.vy = 0
        for x in range(self.lx):
            for y in range(self.ly):
                if self.mapa[x][y] == 0:
                    self.mapa[x][y] = 1
                    c -= 1
                if c <= 0:
                    break
            if c <= 0:
                break
        else:
            self.__init__(self.modo)

    def control(self):
        for e in self.entidades:
            if sn(e):
                e.x = round(e.x)
                e.y = round(e.y)
                self.pensar(e)
                
    def pensar(self, e):
        k = pygame.key.get_pressed()
        if e.control == "player":
            if k[pygame.K_RIGHT]:
                e.vx = 1
                e.vy = 0
            elif k[pygame.K_LEFT]:
                e.vx = -1
                e.vy = 0
            elif k[pygame.K_UP]:
                e.vx = 0
                e.vy = -1
            elif k[pygame.K_DOWN]:
                e.vx = 0
                e.vy = 1
        elif e.control == "player 2":
            if k[pygame.K_d]:
                e.vx = 1
                e.vy = 0
            elif k[pygame.K_a]:
                e.vx = -1
                e.vy = 0
            elif k[pygame.K_w]:
                e.vx = 0
                e.vy = -1
            elif k[pygame.K_s]:
                e.vx = 0
                e.vy = 1
        entidades = {e.control: e for e in self.entidades}
        if self.modo == "1P":
            if e.control == "blinky":
                x = entidades["player"].x
                y = entidades["player"].y
                e.objetivo = [x,y]
            elif e.control == "pinky":
                x = entidades["player"].x + entidades["player"].vx*4
                y = entidades["player"].y + entidades["player"].vy*4
                e.objetivo = [x,y]
            elif e.control == "inky":
                x = (entidades["player"].x + entidades["player"].vx*2) *2 - entidades["blinky"].x
                y = (entidades["player"].y + entidades["player"].vy*2) *2 - entidades["blinky"].y
                e.objetivo = [x,y]
            elif e.control == "clyde":
                d = ((entidades["player"].x - e.x)**2 + (entidades["player"].y - e.y)**2)**0.5
                if d >= min(self.lx/4, 10):
                    x = entidades["player"].x
                    y = entidades["player"].y
                else:
                    x = e.x
                    y = e.y
                e.objetivo = [x,y]
        elif self.modo == "2P":
            if e.control == "blinky":
                x = entidades["player"].x
                y = entidades["player"].y
                e.objetivo = [x,y]
            elif e.control == "pinky":
                x = entidades["player"].x + entidades["player"].vx * 4
                y = entidades["player"].y + entidades["player"].vy * 4
                e.objetivo = [x,y]
            elif e.control == "inky":
                x = entidades["player 2"].x
                y = entidades["player 2"].y
                e.objetivo = [x,y]
            elif e.control == "clyde":
                x = entidades["player 2"].x + entidades["player 2"].vx * 4
                y = entidades["player 2"].y + entidades["player 2"].vy * 4
                e.objetivo = [x,y]
        elif self.modo == "F":
            if e.control == "pacman":
                dist = [((e.x-f.x)**2+(e.y - f.y)**2)**0.5 for f in self.entidades[1:]]
                if self.puntos:
                    d = [((e.x - p[0])**2 + (e.y - p[1])**2)**0.5 for p in self.puntos]
                    c = self.puntos[d.index(min(d))]
                    e.objetivo = c
            elif e.control == "pinky":
                x = entidades["pacman"].x + entidades["pacman"].vx * 4
                y = entidades["pacman"].y + entidades["pacman"].vy * 4
                e.objetivo = [x,y]
            elif e.control == "inky":
                x = (entidades["pacman"].x + entidades["pacman"].vx*2)*2 - entidades["player"].x
                y = (entidades["pacman"].y + entidades["pacman"].vy*2)*2 - entidades["player"].y
                e.objetivo = [x,y]
            elif e.control == "clyde":
                d = ((entidades["pacman"].x - e.x)**2 + (entidades["pacman"].y -e.y)**2)**0.5
                if d >= min(self.lx/4, 10):
                    x = entidades["pacman"].x
                    y = entidades["pacman"].y
                else:
                    x = e.x
                    y = e.y
                e.objetivo = [x,y]
        if e.control in ["blinky","pinky","inky","clyde"]:
            opciones = []
            for dx, dy in [[e.vx,e.vy],[-e.vy, e.vx], [e.vy, -e.vx]]:
                if self.mapa[e.x + dx][e.y + dy] == 0:
                    opciones.append([dx,dy])
            if self.mapa[e.x - e.vx][e.y - e.vy] == 0 and len(opciones) == 0:
                opciones.append([-e.vx, -e.vy])
            d = [((e.x + o[0] - e.objetivo[0])**2 + (e.y + o[1] - e.objetivo[1])**2) for o in opciones]
            if len(d) > 0:
                e.vx, e.vy = opciones[d.index(min(d))]
        elif e.control == "pacman":
            opciones = []
            for dx,dy in [[e.vx,e.vy],[-e.vy, e.vx],[e.vy, -e.vx]]:
                if self.mapa[e.x + dx][e.y + dy] == 0:
                    opciones.append([dx,dy])
            if self.mapa[e.x - e.vx][e.y - e.vy] == 0 and (len(opciones) == 0 or min(dist) < 3):
                opciones.append([-e.vx, -e.vy])
            d = []
            for o in opciones:
                di = ((e.x + o[0] - e.objetivo[0])**2 + (e.y + o[1] - e.objetivo[1])**2)
                for f in self.entidades[1:]:
                    df = ((e.x + o[0] - f.x)**2 + (e.y + o[1] - f.y)**2)
                    if df != 0:
                        di += min(100,100/df**1.5)
                    else:
                        di += 100
                d.append(di)
            if len(d) > 0:
                e.vx, e.vy = opciones[d.index(min(d))]
                    
    def dibujar(self):
        if self.estado == "juego":
            ventana.blit(self.fondo_mapa, (0, 0))
        else:
            ventana.fill((0,0,0)) #color de fondo
            for x in range(self.lx):
                for y in range(self.ly):
                    if self.mapa[x][y] == 1:
                        if self.estado == "victoria":
                            pygame.draw.rect(ventana, (0,0,150), (self.x(x), self.y(y), self.celda, self.celda))
                        elif self.estado == "derrota":
                            pygame.draw.rect(ventana, (150,0,0), (self.x(x), self.y(y), self.celda, self.celda))
                        for i,j in [[0,0], [1,0], [-1,0], [0,1], [0,-1]]:
                            if self.mapa[(x+i)%self.lx][(y+j)%self.ly] == 1:
                                pygame.draw.rect(ventana, (0,0,0), (self.x(x+(1+i)/3), self.y(y+(1+j)/3), self.celda//3+1, self.celda//3+1))
        for p in self.puntos:
            if self.modo != "F":
                pygame.draw.rect(ventana, (255,255,0), (self.x(p[0] +1/3), self.y(p[1] + 1/3), self.celda//3+1, self.celda//3+1))
            else:
                pygame.draw.rect(ventana, (75,75,0), (self.x(p[0] + 1/3), self.y(p[1] + 1/3), self.celda//3+1 , self.celda//3+1))
        for e in self.entidades:
            e.dibujar(self)
        ventana.blit(pygame.font.SysFont("Courier New", 40).render(f"{round(self.porcentaje,1)}% / {round(self.record,1)}%", True, (255,255,255)),(Ancho - 350, Alto - 50))

juego = "menu"
record = 0
fondo = [[choice([0,1]) for _ in range(Alto//100 + 1)] for _ in range(Ancho//100 + 1)]
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                juego = "menu"
                pygame.mixer_music.stop()
                record = 0

    if juego == "menu":
        #FONDO DINAMICO
        for x in range(len(fondo)):
            for y in range(len(fondo[0])):
                if fondo[x][y] == 0:
                    pygame.draw.rect(ventana,(20,20,20), (x*100, y*100,100,100))
                elif fondo[x][y] == 1:
                    pygame.draw.rect(ventana,(25,25,30), (x*100, y*100,100,100))
                if choice(range(1440)) == 0:
                    fondo[x][y] = choice([0,1])
        #OTROS ELEMENTOS
        ventana.blit(pygame.font.SysFont("Courier New", 300).render("PACMAN", True, (255,255,255)),(Ancho//2 - 550, 60))
        ventana.blit(pygame.font.SysFont("Courier New", 30).render("Programado por: Desarrollador de Pixeles", True, (255,255,255)),(Ancho//2 - 350, Alto - 50))
        mx, my = pygame.mouse.get_pos()
        click = pygame.mouse.get_pressed()[0]
        y, sx, sy = 400, 350, 250
        #MODO 1 JUGADOR
        x = Ancho//2 - 550
        if x < mx < x + sx and y < my < y+sy:
            pygame.draw.rect(ventana, (70,70,70),(x,y,sx,sy))
            if click:
                juego = Programa("1P")
        pygame.draw.polygon(ventana, (255,255,0),[[x+100,y+20],[x+100, y + 170],[x+250, y+170],[x+175, y+95],[x+250,y+20]])
        ventana.blit(pygame.font.SysFont("Courier New", 50).render("1 Jugador", True, (255,255,255)),(x+40,y+180))
        #MODO 2 JUGADORES
        x = Ancho // 2 - 175
        if x < mx < x+sx and y < my <y+sy:
            pygame.draw.rect(ventana, (70,70,70),(x,y,sx,sy))
            if click:
                juego = Programa("2P")
        pygame.draw.polygon(ventana, (255,255,0),[[x+60,y+20],[x+60,y+132],[x+172,y+132],[x+172,y+132],[x+116,y+76],[x+172,y+20]])
        pygame.draw.polygon(ventana, (0,255,0),[[x+180,y+50],[x+180,y+162],[x+292,y+162],[x+236,y+106],[x+292,y+50]])
        ventana.blit(pygame.font.SysFont("Courier New",50).render("2 Jugadores", True, (255,255,255)), (x+10,y+180))
        #MODO FANTASMA
        x = Ancho//2+200
        if x < mx < x+sx and y< my < y+sy:
            pygame.draw.rect(ventana, (70,70,70),(x,y,sx,sy))
            if click:
                juego = Programa("F")
        s = 150/7
        i=100
        j=20
        #CUERPO
        for px,py,sx,sy in [[0,2,1,5],[1,1,1,5],[2,0,1,7],[3,0,1,6],[4,0,1,7],[6,2,1,5],[5,1,1,5]]:
            pygame.draw.rect(ventana, (255,0,0), (x+i+px*s,y+j+py*s,sx*s+1,sy*s+1))
        #OJOS
        for px,py,sx,sy in [[1,2.5,2,2],[4,2.5,2,2]]:
            pygame.draw.rect(ventana, (255,255,255),(x+i+px*s,y+j+py*s,sx*s+1,sy*s+1))
        #PUPILAS
        for px,py,sx,sy in [[2,3,1,1],[5,3,1,1]]:
            pygame.draw.rect(ventana, (0,0,0), (x+i+px*s, y+j+py*s, sx*s+1, sy*s+1))
        ventana.blit(pygame.font.SysFont("Courier New",50).render("Fantasma",True,(255,255,255)),(x+55,y+180))
        reloj.tick(144) #FPS
    else:
        juego.control()
        juego.reglas()
        juego.dibujar()
        reloj.tick(juego.fps) #FPS
    pygame.display.flip() #actualizar pantalla