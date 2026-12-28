// The Loo-nar Lander: an outhouse on rockets that flies between the campground and the power yard.
// It needs the power. Stand in it and pay to fly, or pay less to call it over from the other pad.
// Everyone standing in it when it leaves goes along. Nothing can hurt you in the air, and zombies lose track of you.

#using scripts\codescripts\struct;

#using scripts\shared\flag_shared;
#using scripts\shared\util_shared;
#using scripts\shared\ai\zombie_utility;

#insert scripts\shared\shared.gsh;
#insert scripts\shared\version.gsh;
#insert scripts\zm\_zm_utility.gsh;

#using scripts\zm\_zm_audio;
#using scripts\zm\_zm_score;
#using scripts\zm\_zm_utility;
#using scripts\zm\_zm_zonemgr;

#namespace dea_lander;

#precache( "model", "dea_lander" );
#precache( "fx", "fire/fx_fire_barrel_30x30" );
#precache( "fx", "smoke/fx_smk_barrel_30x30" );

#define FARE 500
#define CALL_FARE 250
#define FLY_HEIGHT 640		// high enough to clear the trees by the pads
#define REST 15				// seconds on the ground before it can leave again
#define FLOOR_HEIGHT 18

function start()
{
	level._effect[ "lander_fire" ] = "fire/fx_fire_barrel_30x30";
	level._effect[ "lander_smoke" ] = "smoke/fx_smk_barrel_30x30";

	pads = struct::get_array( "lander_pad", "targetname" );
	level.lander_pads = pads;

	level.lander = util::spawn_model( "dea_lander", pads[ 0 ].origin, pads[ 0 ].angles );
	level.lander.pad = pads[ 0 ];
	level.lander.busy = false;

	// The game kills players it finds outside every area. This tells it to leave passengers alone
	level.player_out_of_playable_area_monitor_callback = &not_flying;

	foreach ( pad in pads )
	{
		pad thread pad_think();
	}
}

function not_flying()
{
	return !IS_TRUE( self.on_lander );
}

// self = a landing pad
function pad_think()
{
	trig = Spawn( "trigger_radius_use", self.origin, 0, 84, 96 );
	trig TriggerIgnoreTeam();
	trig SetCursorHint( "HINT_NOICON" );
	trig SetHintString( "The Loo-nar Lander. It needs power" );

	level flag::wait_till( "power_on" );

	trig thread keep_hint_current( self );

	while ( true )
	{
		trig waittill( "trigger", player );

		if ( level.lander.busy || !zm_utility::is_player_valid( player ) || player zm_utility::in_revive_trigger() || IS_DRINKING( player.is_drinking ) )
		{
			continue;
		}

		here = level.lander.pad == self;
		cost = ( here ? FARE : CALL_FARE );

		if ( !player zm_score::can_player_purchase( cost ) )
		{
			zm_utility::play_sound_at_pos( "no_purchase", trig.origin );
			player zm_audio::create_and_play_dialog( "general", "outofmoney" );
			wait 0.5;
			continue;
		}

		player zm_score::minus_to_player_score( cost );
		zm_utility::play_sound_at_pos( "purchase", trig.origin );
		level thread fly( level.lander.pad, ( here ? other_pad( self ) : self ) );
	}
}

// self = the trigger on a pad
function keep_hint_current( pad )
{
	while ( true )
	{
		if ( level.lander.busy )
		{
			self SetHintString( "The lander is busy" );
		}
		else if ( level.lander.pad == pad )
		{
			self SetHintString( "Step in and hold ^3[{+activate}]^7 to blast off [Cost: " + FARE + "]" );
		}
		else
		{
			self SetHintString( "Hold ^3[{+activate}]^7 to call the lander [Cost: " + CALL_FARE + "]" );
		}

		level waittill( "lander_changed" );
	}
}

function other_pad( pad )
{
	foreach ( other in level.lander_pads )
	{
		if ( other != pad )
		{
			return other;
		}
	}

	return pad;
}

function fly( from, to )
{
	ship = level.lander;
	ship.busy = true;
	level notify( "lander_changed" );

	riders = [];

	foreach ( player in GetPlayers() )
	{
		if ( zm_utility::is_player_valid( player ) && Distance2D( player.origin, from.origin ) < 64 )
		{
			player board( ship, riders.size );
			riders[ riders.size ] = player;
		}
	}

	// The fire and smoke ride along on something small that can be thrown away afterwards
	flame = util::spawn_model( "tag_origin", ship.origin + ( 0, 0, 6 ), ( 0, 0, 0 ) );
	flame LinkTo( ship );
	PlayFXOnTag( level._effect[ "lander_fire" ], flame, "tag_origin" );
	PlayFXOnTag( level._effect[ "lander_smoke" ], flame, "tag_origin" );
	ship PlaySound( "evt_jump_pad_launch" );
	ship PlaySound( "wpn_zmb_inlevel_fire_trap_start" );	// the same roar as the fire traps
	ship PlayLoopSound( "wpn_zmb_inlevel_fire_trap_loop", 1 );
	Earthquake( 0.35, 2.5, from.origin, 900 );
	wait 1.2;

	sky = ( 0, 0, FLY_HEIGHT );
	ship MoveTo( from.origin + sky, 4, 2, 1 );
	ship waittill( "movedone" );
	ship MoveTo( to.origin + sky, 7, 2, 2 );
	ship waittill( "movedone" );
	ship MoveTo( to.origin, 4, 1, 2.5 );
	wait 2.6;
	clear_pad( to );
	Earthquake( 0.3, 1.5, to.origin, 700 );
	ship waittill( "movedone" );

	flame Delete();
	ship StopLoopSound( 1.5 );
	ship PlaySound( "wpn_zmb_inlevel_fire_trap_stop" );
	ship.pad = to;

	// Nobody may be standing in an area that isn't switched on
	zm_zonemgr::enable_zone( to.script_noteworthy );

	for ( i = 0; i < riders.size; i++ )
	{
		if ( isdefined( riders[ i ] ) )
		{
			riders[ i ] thread get_off();
		}
	}

	wait REST;
	ship.busy = false;
	level notify( "lander_changed" );
}

// self = a player
function board( ship, n )
{
	seats = [];
	seats[ 0 ] = ( 4, -8, FLOOR_HEIGHT );
	seats[ 1 ] = ( 4, 10, FLOOR_HEIGHT );
	seats[ 2 ] = ( 20, -8, FLOOR_HEIGHT );
	seats[ 3 ] = ( 20, 10, FLOOR_HEIGHT );

	self.on_lander = true;
	self EnableInvulnerability();
	self zm_utility::increment_ignoreme();
	self SetStance( "stand" );
	self AllowCrouch( false );
	self AllowProne( false );

	self.lander_seat = util::spawn_model( "tag_origin", ship.origin + RotatePoint( seats[ n % 4 ], ship.angles ), ship.angles );
	self.lander_seat LinkTo( ship );
	self PlayerLinkToDelta( self.lander_seat, "tag_origin", 1, 180, 180, 70, 70 );
	self PlayRumbleOnEntity( "damage_heavy" );
}

// self = a player
function get_off()
{
	self endon( "disconnect" );

	self Unlink();
	self AllowCrouch( true );
	self AllowProne( true );

	if ( isdefined( self.lander_seat ) )
	{
		self.lander_seat Delete();
	}

	self.on_lander = false;
	wait 1.5;	// a moment to look round before anything can bite
	self zm_utility::decrement_ignoreme();
	self DisableInvulnerability();
}

function clear_pad( pad )
{
	foreach ( zombie in zombie_utility::get_round_enemy_array() )
	{
		if ( isdefined( zombie ) && IsAlive( zombie ) && Distance2D( zombie.origin, pad.origin ) < 130 )
		{
			zombie DoDamage( zombie.health + 100, zombie.origin );
		}
	}
}
