// The Pack-a-Punch that won't stay put, as in Call of the Dead. There are three machines in the map, in Julian's, in the
// campground and at Lahey's still, but only one of them is ever there. It starts in Julian's. When a new round begins it
// goes up in smoke and turns up in one of the other two places, never in the same one twice in a row.
// It never leaves with somebody's gun in it: then it waits until that gun has been taken, or is lost.

#using scripts\codescripts\struct;

#using scripts\shared\array_shared;
#using scripts\shared\flag_shared;
#using scripts\shared\system_shared;
#using scripts\shared\util_shared;

#insert scripts\shared\shared.gsh;
#insert scripts\shared\version.gsh;

#using scripts\zm\_zm_pack_a_punch;
#using scripts\zm\_zm_pack_a_punch_util;

#namespace dea_pack;

#define HALF_WIDE 64	// half a machine, and half a player: closer than this to its middle and you're standing in it
#define HALF_DEEP 40

REGISTER_SYSTEM( "dea_pack", &__init__, undefined )

// The stock script asks this what to do with each machine. It has to be set before that script makes them
function __init__()
{
	zm_pap_util::init_parameters();
	level.pack_a_punch.custom_power_think = &machine;
	level.pack_on = false;
}

function start()
{
	level thread tell_everyone();

	level waittill( "start_of_round" );	// the first round, in Julian's

	while ( true )
	{
		level waittill( "start_of_round" );
		move();
	}
}

// Said once, a while after the power comes on
function tell_everyone()
{
	level flag::wait_till( "power_on" );
	wait 8;
	IPrintLnBold( "The Pack-a-Punch moves every round: Julian's, the campground or Lahey's still" );
}

// self = a machine's button. Its zbarrier is the machine you see, and its clip the invisible block you bump into
function machine( b_powered )
{
	// Treyarch gives every machine the same name, and then looks its own one up by that name. That only works with one
	self.target = "vending_packapunch_" + self GetEntityNumber();
	self.zbarrier.targetname = self.target;

	first = struct::get( "pack_start", "targetname" );

	if ( Distance2D( self.zbarrier.origin, first.origin ) < 64 )
	{
		level.pack_here = self;
		self.zbarrier _zm_pack_a_punch::set_state_initial();
	}
	else
	{
		self put_away();
	}

	if ( !b_powered )
	{
		level waittill( "Pack_A_Punch_on" );
	}

	WAIT_SERVER_FRAME;	// the stock script switches every button and every hum on first, also the ones that aren't here
	level.pack_on = true;

	if ( level.pack_here == self )
	{
		self.zbarrier _zm_pack_a_punch::set_state_power_on();
	}
	else
	{
		self put_away();
	}
}

function move()
{
	old = level.pack_here;

	do
	{
		level flag::wait_till_clear( "pack_machine_in_use" );
		old TriggerEnable( false );
		wait 0.2;	// whoever pressed the button just before that still gets their turn
	}
	while ( level flag::get( "pack_machine_in_use" ) );

	next = array::random( array::exclude( zm_pap_util::get_triggers(), old ) );
	level.pack_here = next;

	old puff();
	old put_away();
	next puff();
	next put_back();
}

// self = a machine's button
function put_away()
{
	self notify( "put_away" );
	self TriggerEnable( false );

	self.zbarrier _zm_pack_a_punch::set_state_initial();	// so that it starts from the beginning when it comes back
	self.zbarrier _zm_pack_a_punch::set_state_hidden();
	self.zbarrier StopLoopSound( 0.1 );

	self.clip NotSolid();
	self.clip ConnectPaths();
}

// self = a machine's button
function put_back()
{
	if ( level.pack_on )
	{
		self.zbarrier _zm_pack_a_punch::set_state_arriving();
		self.zbarrier PlayLoopSound( "zmb_perks_packa_loop" );
	}
	else
	{
		self.zbarrier _zm_pack_a_punch::set_state_initial();
	}

	self TriggerEnable( true );
	self thread block_when_clear();
}

// Nobody should end up stuck inside it, so you can walk through it until everybody is out of the way
// self = a machine's button
function block_when_clear()
{
	self endon( "put_away" );

	while ( self has_someone_in_it() )
	{
		wait 0.1;
	}

	self.clip Solid();
	self.clip DisconnectPaths();
}

function has_someone_in_it()
{
	wide = AnglesToForward( self.clip.angles );
	deep = AnglesToRight( self.clip.angles );

	foreach ( someone in ArrayCombine( GetPlayers(), GetAITeamArray( level.zombie_team ), true, false ) )
	{
		away = someone.origin - self.clip.origin;

		if ( Abs( VectorDot( away, wide ) ) < HALF_WIDE && Abs( VectorDot( away, deep ) ) < HALF_DEEP && Abs( away[ 2 ] ) < 72 )
		{
			return true;
		}
	}

	return false;
}

// The same smoke and sound as when the mystery box leaves
// self = a machine's button
function puff()
{
	where = self.zbarrier;
	PlayFX( level._effect[ "poltergeist" ], where.origin, AnglesToUp( where.angles ), AnglesToForward( where.angles ) );
	PlaySoundAtPosition( "zmb_box_poof", where.origin );
}
