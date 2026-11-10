#include "cutoff.h"

/* lock 을 쥔 채 부른다. 지난 칸을 만료로 바꾸고, 남은 기한 가운데 가장 이른 것에 alarm 을 맞춘다.
 * alarm 은 카운터가 그 값과 같아지는 순간에만 울린다. 맞추는 사이 기한이 지났을 수 있으므로
 * 맞춘 뒤에 시각을 다시 읽고, 지났으면 돌아가 여기서 만료 처리한다 */
static void service(struct fb3_cutoff *c)
{
	for (;;) {
		uint64_t now = c->port.now_us(c->port.ctx);
		uint64_t next = 0;
		bool pending = false;

		for (unsigned i = 0; i < FB3_CUTOFF_SLOTS; i++) {
			struct fb3_cutoff_slot *slot = &c->slot[i];

			if (slot->state != FB3_CUTOFF_LIVE) {
				continue;
			}
			if (slot->at_us > now) {
				if (!pending || slot->at_us < next) {
					next = slot->at_us;
					pending = true;
				}
			} else if (now - slot->at_us <= FB3_CUTOFF_LATE_US) {
				slot->state = FB3_CUTOFF_EXPIRED;
				c->expired++;
			} else {
				c->fault = true;
			}
		}
		if (!c->fault && pending && !c->port.set_alarm(c->port.ctx, next)) {
			c->fault = true;
		}
		if (c->fault) {
			/* 타이머를 믿을 수 없으면 남은 기한도 지킬 수 없다 */
			for (unsigned i = 0; i < FB3_CUTOFF_SLOTS; i++) {
				if (c->slot[i].state == FB3_CUTOFF_LIVE) {
					c->slot[i].state = FB3_CUTOFF_FAULT;
				}
			}
			c->port.clear_alarm(c->port.ctx);
			return;
		}
		if (!pending) {
			c->port.clear_alarm(c->port.ctx);
			return;
		}
		if (c->port.now_us(c->port.ctx) < next) {
			return;
		}
	}
}

void fb3_cutoff_init(struct fb3_cutoff *c, const struct fb3_cutoff_port *port)
{
	c->port = *port;
	for (unsigned i = 0; i < FB3_CUTOFF_SLOTS; i++) {
		c->slot[i].state = FB3_CUTOFF_IDLE;
		c->slot[i].at_us = 0;
	}
	c->fault = false;
	c->expired = 0;
	c->port.clear_alarm(c->port.ctx);
}

enum fb3_cutoff_state fb3_cutoff_arm(struct fb3_cutoff *c, unsigned slot, uint64_t at_us)
{
	enum fb3_cutoff_state state;

	c->port.lock(c->port.ctx);
	if (c->fault) {
		state = FB3_CUTOFF_FAULT;
	} else if (at_us <= c->port.now_us(c->port.ctx)) {
		state = FB3_CUTOFF_EXPIRED;
	} else {
		c->slot[slot].state = FB3_CUTOFF_LIVE;
		c->slot[slot].at_us = at_us;
		service(c);
		state = c->slot[slot].state;
		if (state != FB3_CUTOFF_LIVE) {
			c->slot[slot].state = FB3_CUTOFF_IDLE;
		}
	}
	c->port.unlock(c->port.ctx);
	return state;
}

void fb3_cutoff_cancel(struct fb3_cutoff *c, unsigned slot)
{
	c->port.lock(c->port.ctx);
	c->slot[slot].state = FB3_CUTOFF_IDLE;
	service(c);
	c->port.unlock(c->port.ctx);
}

enum fb3_cutoff_state fb3_cutoff_query(struct fb3_cutoff *c, unsigned slot)
{
	enum fb3_cutoff_state state;

	c->port.lock(c->port.ctx);
	if (c->slot[slot].state == FB3_CUTOFF_LIVE && c->slot[slot].at_us <= c->port.now_us(c->port.ctx)) {
		service(c);
	}
	state = c->slot[slot].state;
	c->port.unlock(c->port.ctx);
	return state;
}

void fb3_cutoff_on_alarm(struct fb3_cutoff *c)
{
	c->port.lock(c->port.ctx);
	service(c);
	c->port.unlock(c->port.ctx);
}
